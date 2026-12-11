#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "HighlandGameMode.generated.h"

UCLASS()
class CALIFORNIAAUTOCLUB_API AStage0HUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
};

UCLASS()
class CALIFORNIAAUTOCLUB_API AHighlandGameMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    AHighlandGameMode();
};
