#include "HighlandScene.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
    struct FBoxRecord
    {
        FString Id;
        FString Kind;
        FVector Center;
        FVector Size;
        FLinearColor Color;
        double Heading = 0.0;
        bool bCollision = false;
    };

    bool ReadNumbers(const TSharedPtr<FJsonObject>& Object, const TCHAR* Key, int32 Count, TArray<double>& Out)
    {
        const TArray<TSharedPtr<FJsonValue>>* Values = nullptr;
        if (!Object.IsValid() || !Object->TryGetArrayField(Key, Values) || !Values || Values->Num() != Count)
        { return false; }
        Out.Reset();
        for (const TSharedPtr<FJsonValue>& Value : *Values)
        {
            double Number = 0.0;
            if (!Value.IsValid() || !Value->TryGetNumber(Number) || !FMath::IsFinite(Number)) { return false; }
            Out.Add(Number);
        }
        return true;
    }

    FVector ToUnreal(const TArray<double>& V) { return FVector(100.0 * V[0], -100.0 * V[1], 100.0 * V[2]); }
}

AHighlandScene::AHighlandScene()
{
    PrimaryActorTick.bCanEverTick = false;
    SceneRoot = CreateDefaultSubobject<USceneComponent>(TEXT("SceneRoot"));
    SetRootComponent(SceneRoot);
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
    CubeMesh = Cube.Object;
}

void AHighlandScene::OnConstruction(const FTransform& Transform)
{
    Super::OnConstruction(Transform);
    RebuildScene();
}

void AHighlandScene::BeginPlay()
{
    Super::BeginPlay();
    RebuildScene();
}

void AHighlandScene::ClearGeometry()
{
    for (UStaticMeshComponent* Component : GeneratedComponents)
    {
        if (IsValid(Component)) { RemoveInstanceComponent(Component); Component->DestroyComponent(); }
    }
    GeneratedComponents.Reset();
}

void AHighlandScene::RebuildScene()
{
    bSceneReady = false;
    ClearGeometry();
    const FString Filename = FPaths::Combine(FPaths::ProjectContentDir(), TEXT("Prototype/highland_stage0.json"));
    FString Text;
    TSharedPtr<FJsonObject> Root;
    auto Fail = [this](const FString& Why)
    {
        SceneStatus = TEXT("ERROR: ") + Why;
        UE_LOG(LogTemp, Error, TEXT("California Auto Club: %s"), *SceneStatus);
    };
    if (!GetActorTransform().Equals(FTransform::Identity, 0.001))
    { Fail(TEXT("scene actor must remain at the world origin with identity rotation and scale")); return; }
    if (!FFileHelper::LoadFileToString(Text, *Filename)) { Fail(TEXT("missing Prototype/highland_stage0.json; run setup_highland.py")); return; }
    if (Text.Len() > 8 * 1024 * 1024) { Fail(TEXT("scene exceeds 8 MiB limit")); return; }
    if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root.IsValid())
    { Fail(TEXT("invalid JSON")); return; }
    double Version = 0;
    FString SceneId;
    if (!Root->TryGetNumberField(TEXT("schema_version"), Version) || Version != 1.0 ||
        !Root->TryGetStringField(TEXT("scene_id"), SceneId) || SceneId.IsEmpty())
    { Fail(TEXT("expected schema_version=1 and scene_id")); return; }
    const TSharedPtr<FJsonObject>* CoordinateObject = nullptr;
    FString Units, Axes;
    if (!Root->TryGetObjectField(TEXT("coordinate_system"), CoordinateObject) || !CoordinateObject ||
        !(*CoordinateObject)->TryGetStringField(TEXT("units"), Units) || Units != TEXT("metres") ||
        !(*CoordinateObject)->TryGetStringField(TEXT("local_axes"), Axes) || Axes != TEXT("X=grid east,Y=grid north,Z=up"))
    { Fail(TEXT("unsupported coordinate system; expected local grid east/north/up in metres")); return; }
    TArray<double> Bounds;
    if (!ReadNumbers(Root, TEXT("bounds_m"), 4, Bounds) || Bounds[0] >= Bounds[2] || Bounds[1] >= Bounds[3])
    { Fail(TEXT("invalid bounds_m")); return; }
    for (double Value : Bounds)
    { if (FMath::Abs(Value) > 100000.0) { Fail(TEXT("bounds are outside Stage 0 limits")); return; } }
    const TSharedPtr<FJsonObject>* SpawnObject = nullptr;
    TArray<double> Position;
    double Heading = 0.0;
    if (!Root->TryGetObjectField(TEXT("spawn"), SpawnObject) || !SpawnObject ||
        !ReadNumbers(*SpawnObject, TEXT("position_m"), 3, Position) ||
        !(*SpawnObject)->TryGetNumberField(TEXT("heading_deg"), Heading) || !FMath::IsFinite(Heading))
    { Fail(TEXT("invalid spawn")); return; }
    if (Position[0] < Bounds[0] || Position[0] > Bounds[2] || Position[1] < Bounds[1] || Position[1] > Bounds[3] ||
        Position[2] < 0.75 || Position[2] > 10.0)
    { Fail(TEXT("spawn must be inside bounds and 0.75–10m above ground")); return; }
    const TArray<TSharedPtr<FJsonValue>>* Primitives = nullptr;
    if (!Root->TryGetArrayField(TEXT("primitives"), Primitives) || !Primitives || Primitives->Num() < 1 || Primitives->Num() > 5000)
    { Fail(TEXT("expected 1–5000 box primitives")); return; }
    TArray<FBoxRecord> Records;
    TSet<FString> SeenIds;
    for (int32 Index = 0; Index < Primitives->Num(); ++Index)
    {
        const TSharedPtr<FJsonValue>& Value = (*Primitives)[Index];
        const TSharedPtr<FJsonObject>* ObjectPtr = nullptr;
        if (!Value.IsValid() || !Value->TryGetObject(ObjectPtr) || !ObjectPtr || !ObjectPtr->IsValid())
        { Fail(FString::Printf(TEXT("primitive %d is not an object"), Index)); return; }
        const TSharedPtr<FJsonObject>& Object = *ObjectPtr;
        FBoxRecord Record;
        TArray<double> Center, Size, Color;
        FString Status;
        const TArray<TSharedPtr<FJsonValue>>* SourceIds = nullptr;
        if (!Object->TryGetStringField(TEXT("id"), Record.Id) || Record.Id.IsEmpty() || SeenIds.Contains(Record.Id) ||
            !Object->TryGetStringField(TEXT("kind"), Record.Kind) || Record.Kind.IsEmpty() ||
            !ReadNumbers(Object, TEXT("center_m"), 3, Center) || !ReadNumbers(Object, TEXT("size_m"), 3, Size) ||
            !ReadNumbers(Object, TEXT("color_rgb"), 3, Color) ||
            !Object->TryGetNumberField(TEXT("rotation_deg"), Record.Heading) || !FMath::IsFinite(Record.Heading) ||
            !Object->TryGetBoolField(TEXT("collision"), Record.bCollision) ||
            !Object->TryGetStringField(TEXT("geometry_status"), Status) || Status != TEXT("invented_placeholder") ||
            !Object->TryGetArrayField(TEXT("source_ids"), SourceIds) || !SourceIds)
        { Fail(FString::Printf(TEXT("invalid or non-placeholder primitive %d"), Index)); return; }
        // Reference IDs may establish existence/context while geometry remains synthetic.
        // The producer checks these against its source catalog; runtime requires valid strings.
        for (const TSharedPtr<FJsonValue>& SourceValue : *SourceIds)
        {
            FString SourceId;
            if (!SourceValue.IsValid() || !SourceValue->TryGetString(SourceId) || SourceId.IsEmpty())
            { Fail(FString::Printf(TEXT("primitive %d contains an invalid source ID"), Index)); return; }
        }
        for (int32 Axis = 0; Axis < 3; ++Axis)
        {
            if (Size[Axis] <= 0.0 || Size[Axis] > 20000.0 || FMath::Abs(Center[Axis]) > 100000.0 || Color[Axis] < 0.0 || Color[Axis] > 1.0)
            { Fail(FString::Printf(TEXT("primitive %d has invalid size, position or color"), Index)); return; }
        }
        SeenIds.Add(Record.Id);
        Record.Center = ToUnreal(Center);
        // Engine cube has 100cm sides: meter dimensions are also its scale factors.
        Record.Size = FVector(Size[0], Size[1], Size[2]);
        Record.Color = FLinearColor(Color[0], Color[1], Color[2], 1.0);
        Records.Add(Record);
    }
    if (!CubeMesh) { Fail(TEXT("built-in Engine cube missing")); return; }
    UMaterialInterface* Material = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/PrototypeAssets/M_Stage0.M_Stage0"));
    if (!Material)
    {
        Material = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
        UE_LOG(LogTemp, Warning, TEXT("M_Stage0 missing: using default material; run setup_highland.py for colors."));
    }
    for (int32 Index = 0; Index < Records.Num(); ++Index)
    {
        const FBoxRecord& Record = Records[Index];
        UStaticMeshComponent* Component = NewObject<UStaticMeshComponent>(this, NAME_None, RF_Transient);
        Component->SetStaticMesh(CubeMesh);
        Component->SetMobility(EComponentMobility::Movable);
        Component->SetupAttachment(SceneRoot);
        Component->SetRelativeLocation(Record.Center);
        Component->SetRelativeRotation(FRotator(0.0, -Record.Heading, 0.0));
        Component->SetRelativeScale3D(Record.Size);
        Component->SetCollisionEnabled(Record.bCollision ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
        Component->SetCollisionObjectType(ECC_WorldStatic);
        Component->SetCollisionResponseToAllChannels(ECR_Block);
        Component->SetHiddenInGame(Record.Kind == TEXT("boundary"));
        Component->ComponentTags.Add(FName(*Record.Id));
        if (Material)
        {
            UMaterialInstanceDynamic* Instance = UMaterialInstanceDynamic::Create(Material, Component);
            Instance->SetVectorParameterValue(TEXT("Color"), Record.Color);
            Component->SetMaterial(0, Instance);
        }
        AddInstanceComponent(Component);
        GeneratedComponents.Add(Component);
        Component->RegisterComponent();
    }
    MinimumLocalM = FVector2D(Bounds[0], Bounds[1]);
    MaximumLocalM = FVector2D(Bounds[2], Bounds[3]);
    CarSpawn = FTransform(FRotator(0.0, -Heading, 0.0), ToUnreal(Position));
    bSceneReady = true;
    SceneStatus = FString::Printf(TEXT("%s | %d synthetic boxes"), *SceneId, Records.Num());
}

bool AHighlandScene::IsWithinBounds(const FVector& WorldLocation) const
{
    const double X = WorldLocation.X / 100.0;
    const double Y = -WorldLocation.Y / 100.0;
    return bSceneReady && X >= MinimumLocalM.X && X <= MaximumLocalM.X && Y >= MinimumLocalM.Y && Y <= MaximumLocalM.Y;
}
