#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "Stage0CarPawn.generated.h"

class UBoxComponent;
class UStaticMeshComponent;
class USpringArmComponent;
class UCameraComponent;
class AHighlandScene;

/** Flat-ground kinematic testing vehicle. No calibrated period dynamics or suspension. */
UCLASS()
class CALIFORNIAAUTOCLUB_API AStage0CarPawn : public APawn
{
    GENERATED_BODY()
public:
    AStage0CarPawn();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;
    float GetSpeedKmh() const { return SpeedCmPerSecond * 0.036f; }
    const FString& GetDriveStatus() const { return DriveStatus; }
    bool IsCockpitView() const { return bCockpit; }
    void ResetCar();

private:
    UPROPERTY() TObjectPtr<UBoxComponent> CollisionBox;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Body;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Cabin;
    UPROPERTY() TObjectPtr<USpringArmComponent> ChaseArm;
    UPROPERTY() TObjectPtr<UCameraComponent> ChaseCamera;
    UPROPERTY() TObjectPtr<UCameraComponent> CockpitCamera;
    UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Wheels;
    UPROPERTY() TObjectPtr<AHighlandScene> Scene;
    float SpeedCmPerSecond = 0.f;
    float DriveInput = 0.f;
    float SteerInput = 0.f;
    float BrakeInput = 0.f;
    float SmoothedSteer = 0.f;
    bool bCockpit = false;
    FString DriveStatus = TEXT("Uncalibrated flat-ground harness");
    void SetDrive(float Value);
    void SetSteer(float Value);
    void SetBrake(float Value);
    void ToggleCamera();
    void TogglePause();
    void StepDriving(float Dt);
    void ApplyColors();
};
