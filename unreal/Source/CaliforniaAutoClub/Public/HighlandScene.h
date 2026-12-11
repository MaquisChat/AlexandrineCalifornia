#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "HighlandScene.generated.h"

class UStaticMesh;
class UStaticMeshComponent;
class USceneComponent;

/** Reads only the generated Stage 0 scene. No archival photo pixels or historical inference. */
UCLASS()
class CALIFORNIAAUTOCLUB_API AHighlandScene : public AActor
{
    GENERATED_BODY()
public:
    AHighlandScene();
    virtual void OnConstruction(const FTransform& Transform) override;
    virtual void BeginPlay() override;

    UFUNCTION(CallInEditor, Category="Stage 0")
    void RebuildScene();

    bool IsSceneReady() const { return bSceneReady; }
    const FString& GetSceneStatus() const { return SceneStatus; }
    const FTransform& GetSpawnTransform() const { return CarSpawn; }
    bool IsWithinBounds(const FVector& WorldLocation) const;

private:
    UPROPERTY() TObjectPtr<USceneComponent> SceneRoot;
    UPROPERTY() TObjectPtr<UStaticMesh> CubeMesh;
    UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> GeneratedComponents;
    bool bSceneReady = false;
    FString SceneStatus = TEXT("Scene not loaded");
    FTransform CarSpawn = FTransform::Identity;
    FVector2D MinimumLocalM = FVector2D::ZeroVector;
    FVector2D MaximumLocalM = FVector2D::ZeroVector;
    void ClearGeometry();
};
