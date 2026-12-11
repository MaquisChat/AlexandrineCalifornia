using UnrealBuildTool;
using System.Collections.Generic;

public class CaliforniaAutoClubTarget : TargetRules
{
    public CaliforniaAutoClubTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.V5;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_4;
        ExtraModuleNames.Add("CaliforniaAutoClub");
    }
}
