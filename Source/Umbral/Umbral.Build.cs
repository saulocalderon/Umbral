// Copyright Epic Games, Inc. All Rights Reserved.

using UnrealBuildTool;

public class Umbral : ModuleRules
{
	public Umbral(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[] {
			"Core",
			"CoreUObject",
			"Engine",
			"InputCore",
			"EnhancedInput",
			"AIModule",
			"StateTreeModule",
			"GameplayStateTreeModule",
			"UMG",
			"Slate"
		});

		PrivateDependencyModuleNames.AddRange(new string[] { });

		PublicIncludePaths.AddRange(new string[] {
			"Umbral",
			"Umbral/Variant_Platforming",
			"Umbral/Variant_Platforming/Animation",
			"Umbral/Variant_Combat",
			"Umbral/Variant_Combat/AI",
			"Umbral/Variant_Combat/Animation",
			"Umbral/Variant_Combat/Gameplay",
			"Umbral/Variant_Combat/Interfaces",
			"Umbral/Variant_Combat/UI",
			"Umbral/Variant_SideScrolling",
			"Umbral/Variant_SideScrolling/AI",
			"Umbral/Variant_SideScrolling/Gameplay",
			"Umbral/Variant_SideScrolling/Interfaces",
			"Umbral/Variant_SideScrolling/UI"
		});

		// Uncomment if you are using Slate UI
		// PrivateDependencyModuleNames.AddRange(new string[] { "Slate", "SlateCore" });

		// Uncomment if you are using online features
		// PrivateDependencyModuleNames.Add("OnlineSubsystem");

		// To include OnlineSubsystemSteam, add it to the plugins section in your uproject file with the Enabled attribute set to true
	}
}
