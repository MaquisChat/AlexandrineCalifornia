#include "HighlandGameMode.h"
#include "Stage0CarPawn.h"
#include "HighlandScene.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"

AHighlandGameMode::AHighlandGameMode()
{
    DefaultPawnClass = AStage0CarPawn::StaticClass();
    HUDClass = AStage0HUD::StaticClass();
}

void AStage0HUD::DrawHUD()
{
    Super::DrawHUD();
    if (!Canvas || !GEngine) { return; }
    const float Width = FMath::Min(static_cast<float>(Canvas->SizeX) - 32.f, 840.f);
    DrawRect(FLinearColor(0.f, 0.f, 0.f, 0.78f), 16.f, 16.f, Width, 175.f);
    float Y = 25.f;
    auto Line = [this, &Y](const FString& Text, const FLinearColor& Color)
    {
        DrawText(Text, Color, 26.f, Y, GEngine->GetSmallFont(), 1.f, false);
        Y += 22.f;
    };
    Line(TEXT("CALIFORNIA AUTO CLUB | STAGE 0 - SYNTHETIC GREYBOX"), FLinearColor(1.f, 0.8f, 0.35f));
    Line(TEXT("Road widths, buildings, car and handling are placeholders; historical reconstruction has not begun."), FLinearColor::White);
    Line(TEXT("W/S or triggers: forward / brake then reverse | A/D or left stick: steer | Space / A: brake"), FLinearColor::White);
    Line(TEXT("R / Y: reset | C / B: camera | P / Start: pause | Esc: leave Play-In-Editor"), FLinearColor::White);
    if (const AStage0CarPawn* Car = PlayerOwner ? Cast<AStage0CarPawn>(PlayerOwner->GetPawn()) : nullptr)
    {
        Line(FString::Printf(TEXT("Speed: %.1f km/h (%.1f mph) | %s view%s"), Car->GetSpeedKmh(), Car->GetSpeedKmh() / 1.609344f,
            Car->IsCockpitView() ? TEXT("cockpit") : TEXT("chase"),
            GetWorld()->IsPaused() ? TEXT(" | PAUSED - P / Start to resume") : TEXT("")), FLinearColor(0.65f, 0.9f, 1.f));
        Line(Car->GetDriveStatus(), FLinearColor::White);
    }
    if (const AHighlandScene* Scene = Cast<AHighlandScene>(UGameplayStatics::GetActorOfClass(GetWorld(), AHighlandScene::StaticClass())))
    {
        Line(Scene->GetSceneStatus(), Scene->IsSceneReady() ? FLinearColor(0.5f, 1.f, 0.65f) : FLinearColor(1.f, 0.35f, 0.25f));
    }
}
