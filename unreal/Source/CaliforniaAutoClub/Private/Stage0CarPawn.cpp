#include "Stage0CarPawn.h"
#include "HighlandScene.h"
#include "Camera/CameraComponent.h"
#include "Components/BoxComponent.h"
#include "Components/InputComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"
#include "CollisionQueryParams.h"
#include "CollisionShape.h"

AStage0CarPawn::AStage0CarPawn()
{
    PrimaryActorTick.bCanEverTick = true;
    CollisionBox = CreateDefaultSubobject<UBoxComponent>(TEXT("CarCollision"));
    SetRootComponent(CollisionBox);
    CollisionBox->SetBoxExtent(FVector(210.0, 95.0, 75.0));
    CollisionBox->SetCollisionProfileName(TEXT("Pawn"));
    CollisionBox->SetSimulatePhysics(false);
    CollisionBox->SetCanEverAffectNavigation(false);
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cylinder(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
    Body = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("PlaceholderBody"));
    Body->SetupAttachment(CollisionBox);
    Body->SetStaticMesh(Cube.Object);
    Body->SetRelativeScale3D(FVector(4.2, 1.8, 0.7));
    Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Cabin = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("PlaceholderCabin"));
    Cabin->SetupAttachment(CollisionBox);
    Cabin->SetStaticMesh(Cube.Object);
    Cabin->SetRelativeLocation(FVector(-35.0, 0.0, 65.0));
    Cabin->SetRelativeScale3D(FVector(1.8, 1.5, 0.65));
    Cabin->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    for (int32 Index = 0; Index < 4; ++Index)
    {
        UStaticMeshComponent* Wheel = CreateDefaultSubobject<UStaticMeshComponent>(*FString::Printf(TEXT("Wheel%d"), Index));
        Wheel->SetupAttachment(CollisionBox);
        Wheel->SetStaticMesh(Cylinder.Object);
        Wheel->SetRelativeLocation(FVector(Index < 2 ? 135.0 : -135.0, Index % 2 == 0 ? -92.0 : 92.0, -47.5));
        Wheel->SetRelativeRotation(FRotator(0.0, 0.0, 90.0));
        Wheel->SetRelativeScale3D(FVector(0.65, 0.65, 0.22));
        Wheel->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Wheels.Add(Wheel);
    }
    ChaseArm = CreateDefaultSubobject<USpringArmComponent>(TEXT("ChaseArm"));
    ChaseArm->SetupAttachment(CollisionBox);
    ChaseArm->TargetArmLength = 780.0f;
    ChaseArm->SetRelativeLocation(FVector(0.0, 0.0, 130.0));
    ChaseArm->SetRelativeRotation(FRotator(-17.0, 0.0, 0.0));
    ChaseArm->bEnableCameraLag = true;
    ChaseArm->CameraLagSpeed = 8.0f;
    ChaseArm->bUsePawnControlRotation = false;
    ChaseArm->bDoCollisionTest = true;
    ChaseCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("ChaseCamera"));
    ChaseCamera->SetupAttachment(ChaseArm, USpringArmComponent::SocketName);
    ChaseCamera->FieldOfView = 75.0f;
    CockpitCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("CockpitCamera"));
    CockpitCamera->SetupAttachment(CollisionBox);
    CockpitCamera->SetRelativeLocation(FVector(70.0, -35.0, 75.0));
    CockpitCamera->FieldOfView = 80.0f;
    CockpitCamera->SetActive(false);
}

void AStage0CarPawn::BeginPlay()
{
    Super::BeginPlay();
    Scene = Cast<AHighlandScene>(UGameplayStatics::GetActorOfClass(GetWorld(), AHighlandScene::StaticClass()));
    if (!Scene) { Scene = GetWorld()->SpawnActor<AHighlandScene>(); }
    // OnConstruction builds the scene even if actor BeginPlay ordering differs.
    if (Scene && !Scene->IsSceneReady()) { Scene->RebuildScene(); }
    ApplyColors();
    ResetCar();
    if (APlayerController* PC = Cast<APlayerController>(GetController()))
    {
        PC->bShowMouseCursor = false;
        PC->SetInputMode(FInputModeGameOnly());
    }
}

void AStage0CarPawn::ApplyColors()
{
    UMaterialInterface* Material = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/PrototypeAssets/M_Stage0.M_Stage0"));
    if (!Material) { return; }
    auto ColorPart = [Material](UStaticMeshComponent* Part, const FLinearColor& Color)
    {
        UMaterialInstanceDynamic* Instance = UMaterialInstanceDynamic::Create(Material, Part);
        Instance->SetVectorParameterValue(TEXT("Color"), Color);
        Part->SetMaterial(0, Instance);
    };
    ColorPart(Body, FLinearColor(0.38f, 0.08f, 0.05f));
    ColorPart(Cabin, FLinearColor(0.10f, 0.15f, 0.17f));
    for (UStaticMeshComponent* Wheel : Wheels) { ColorPart(Wheel, FLinearColor(0.025f, 0.025f, 0.025f)); }
}

void AStage0CarPawn::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
    Super::SetupPlayerInputComponent(PlayerInputComponent);
    PlayerInputComponent->BindAxis(TEXT("Drive"), this, &AStage0CarPawn::SetDrive);
    PlayerInputComponent->BindAxis(TEXT("Steer"), this, &AStage0CarPawn::SetSteer);
    PlayerInputComponent->BindAxis(TEXT("Brake"), this, &AStage0CarPawn::SetBrake);
    PlayerInputComponent->BindAction(TEXT("ResetCar"), IE_Pressed, this, &AStage0CarPawn::ResetCar);
    PlayerInputComponent->BindAction(TEXT("ToggleCamera"), IE_Pressed, this, &AStage0CarPawn::ToggleCamera);
    FInputActionBinding& PauseBinding = PlayerInputComponent->BindAction(TEXT("Pause"), IE_Pressed, this, &AStage0CarPawn::TogglePause);
    PauseBinding.bExecuteWhenPaused = true;
}

void AStage0CarPawn::SetDrive(float Value) { DriveInput = FMath::Clamp(Value, -1.f, 1.f); }
void AStage0CarPawn::SetSteer(float Value) { SteerInput = FMath::Clamp(Value, -1.f, 1.f); }
void AStage0CarPawn::SetBrake(float Value) { BrakeInput = FMath::Clamp(Value, 0.f, 1.f); }

void AStage0CarPawn::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!Scene || !Scene->IsSceneReady() || !FMath::IsFinite(DeltaSeconds) || DeltaSeconds <= 0.f) { return; }
    // Discard excess wall time after a long stall; do not leap through the scene.
    const float Dt = FMath::Min(DeltaSeconds, 0.1f);
    const int32 Steps = FMath::Clamp(FMath::CeilToInt(Dt / (1.f / 120.f)), 1, 12);
    for (int32 Step = 0; Step < Steps; ++Step) { StepDriving(Dt / Steps); }
    if (!Scene->IsWithinBounds(GetActorLocation()))
    {
        ResetCar();
        DriveStatus = TEXT("Returned to spawn: outside development bounds");
    }
}

void AStage0CarPawn::StepDriving(float Dt)
{
    constexpr float ForwardAcceleration = 320.f; // cm/s^2; development setting, not period data.
    constexpr float ReverseAcceleration = 190.f;
    constexpr float Braking = 800.f;
    constexpr float CoastDrag = 90.f;
    if (BrakeInput > 0.01f)
    {
        SpeedCmPerSecond = FMath::FInterpConstantTo(SpeedCmPerSecond, 0.f, Dt, Braking * BrakeInput);
    }
    else if (DriveInput > 0.01f)
    {
        SpeedCmPerSecond = SpeedCmPerSecond < -1.f
            ? FMath::FInterpConstantTo(SpeedCmPerSecond, 0.f, Dt, Braking * DriveInput)
            : SpeedCmPerSecond + ForwardAcceleration * DriveInput * Dt;
    }
    else if (DriveInput < -0.01f)
    {
        SpeedCmPerSecond = SpeedCmPerSecond > 1.f
            ? FMath::FInterpConstantTo(SpeedCmPerSecond, 0.f, Dt, Braking * -DriveInput)
            : SpeedCmPerSecond + ReverseAcceleration * DriveInput * Dt;
    }
    else { SpeedCmPerSecond = FMath::FInterpConstantTo(SpeedCmPerSecond, 0.f, Dt, CoastDrag); }
    SpeedCmPerSecond = FMath::Clamp(SpeedCmPerSecond, -450.f, 1400.f);
    SmoothedSteer = FMath::FInterpTo(SmoothedSteer, SteerInput, Dt, 6.f);
    const double YawDelta = FMath::RadiansToDegrees((SpeedCmPerSecond / 280.0) * FMath::Tan(FMath::DegreesToRadians(28.0 * SmoothedSteer))) * Dt;
    FRotator ProposedRotation = GetActorRotation();
    ProposedRotation.Yaw += YawDelta;
    FCollisionQueryParams Params(SCENE_QUERY_STAT(Stage0Rotation), false, this);
    // Actor sweeps do not sweep rotation: explicitly reject a proposed overlapping orientation.
    const bool bRotationBlocked = GetWorld()->OverlapBlockingTestByChannel(
        GetActorLocation(), ProposedRotation.Quaternion(), ECC_Pawn,
        FCollisionShape::MakeBox(CollisionBox->GetScaledBoxExtent()), Params);
    if (bRotationBlocked)
    {
        SpeedCmPerSecond = 0.f;
        DriveStatus = TEXT("Collision stop - reverse out or press R to reset");
        return;
    }
    SetActorRotation(ProposedRotation);
    FHitResult Hit;
    AddActorWorldOffset(GetActorForwardVector() * (SpeedCmPerSecond * Dt), true, &Hit);
    if (Hit.bBlockingHit)
    {
        SpeedCmPerSecond = 0.f;
        DriveStatus = TEXT("Collision stop - reverse out or press R to reset");
    }
    else if (FMath::Abs(SpeedCmPerSecond) > 5.f)
    {
        DriveStatus = TEXT("Uncalibrated flat-ground driving harness");
    }
}

void AStage0CarPawn::ResetCar()
{
    SpeedCmPerSecond = 0.f;
    SmoothedSteer = 0.f;
    if (!Scene || !Scene->IsSceneReady())
    {
        DriveStatus = TEXT("Scene unavailable; inspect Output Log and run setup_highland.py");
        return;
    }
    FCollisionQueryParams Params(SCENE_QUERY_STAT(Stage0Spawn), false, this);
    const FTransform& Spawn = Scene->GetSpawnTransform();
    if (GetWorld()->OverlapBlockingTestByChannel(Spawn.GetLocation(), Spawn.GetRotation(), ECC_Pawn,
        FCollisionShape::MakeBox(CollisionBox->GetScaledBoxExtent()), Params))
    {
        DriveStatus = TEXT("ERROR: spawn overlaps geometry; correct scene JSON");
        UE_LOG(LogTemp, Error, TEXT("California Auto Club: car spawn overlaps geometry."));
        return;
    }
    SetActorTransform(Spawn, false, nullptr, ETeleportType::TeleportPhysics);
    DriveStatus = TEXT("Reset to prototype spawn; handling is uncalibrated");
}

void AStage0CarPawn::ToggleCamera()
{
    bCockpit = !bCockpit;
    ChaseCamera->SetActive(!bCockpit);
    CockpitCamera->SetActive(bCockpit);
    Body->SetOwnerNoSee(bCockpit);
    Cabin->SetOwnerNoSee(bCockpit);
    for (UStaticMeshComponent* Wheel : Wheels) { Wheel->SetOwnerNoSee(bCockpit); }
}

void AStage0CarPawn::TogglePause()
{
    if (APlayerController* PC = Cast<APlayerController>(GetController()))
    {
        PC->SetPause(!GetWorld()->IsPaused());
    }
}
