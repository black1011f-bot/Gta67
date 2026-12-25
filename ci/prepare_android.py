#!/usr/bin/env python3
"""Apply reproducible Android settings to the SanAndreasUnity submodule."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "SanAndreasUnity"
SETTINGS = PROJECT / "ProjectSettings" / "ProjectSettings.asset"
GAME_MANAGER = PROJECT / "Assets" / "Scripts" / "Behaviours" / "GameManager.cs"
GAME_MANAGER_PREFAB = PROJECT / "Assets" / "Prefabs" / "GameManager.prefab"

def replace_once(path: Path, pattern: str, replacement: str, label: str) -> None:
    if not path.is_file():
        raise SystemExit(f"Required file not found: {path}")
    original = path.read_text(encoding="utf-8-sig")
    updated, count = re.subn(pattern, replacement, original, count=1, flags=re.MULTILINE)
    if count != 1:
        raise SystemExit(f"Could not safely apply '{label}' in {path} (matches: {count})")
    path.write_text(updated, encoding="utf-8")

if not (PROJECT / ".git").exists() and not (PROJECT / ".git").is_file():
    raise SystemExit("SanAndreasUnity submodule is missing. Clone with --recurse-submodules.")

# Give the Android package its own identity and a 64-bit target.
replace_once(SETTINGS, r"^  companyName:.*$", "  companyName: Gta67", "company name")
replace_once(SETTINGS, r"^  productName:.*$", "  productName: Gta67", "application name")
replace_once(SETTINGS, r"^    Android: com\.SAUnity\.SAUnity$", "    Android: com.gta67.mobile", "Android package id")
replace_once(SETTINGS, r"^  AndroidMinSdkVersion: 19$", "  AndroidMinSdkVersion: 23", "minimum Android version")
replace_once(SETTINGS, r"^  AndroidTargetArchitectures: 1$", "  AndroidTargetArchitectures: 2", "ARM64 architecture")

# Raise the source defaults and the serialized GameManager prefab values.
# This is a target configuration, not a guarantee of 60 FPS on-device.
replace_once(GAME_MANAGER, r"m_defaultMaxFpsOnMobile = 25;", "m_defaultMaxFpsOnMobile = 60;", "mobile frame-rate cap")
replace_once(GAME_MANAGER, r"m_defaultPhysicsUpdateRateOnMobile = 20;", "m_defaultPhysicsUpdateRateOnMobile = 30;", "mobile physics source default")
replace_once(GAME_MANAGER_PREFAB, r"^  m_defaultMaxFpsOnMobile: 30$", "  m_defaultMaxFpsOnMobile: 60", "serialized mobile frame-rate cap")
replace_once(GAME_MANAGER_PREFAB, r"^  m_defaultPhysicsUpdateRateOnMobile: 60$", "  m_defaultPhysicsUpdateRateOnMobile: 30", "serialized mobile physics rate")

assets = PROJECT / "Assets" / "Gta67"
editor = PROJECT / "Assets" / "Editor"
assets.mkdir(parents=True, exist_ok=True)
editor.mkdir(parents=True, exist_ok=True)

runtime_source = r'''using UnityEngine;

namespace Gta67.Mobile
{
    internal static class AndroidRuntimeSettings
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        private static void Apply()
        {
            if (Application.platform != RuntimePlatform.Android)
                return;

            QualitySettings.vSyncCount = 0;
            Application.targetFrameRate = 60;
            Screen.sleepTimeout = SleepTimeout.NeverSleep;
            QualitySettings.SetQualityLevel(0, true);
        }
    }
}
'''
(assets / "AndroidRuntimeSettings.cs").write_text(runtime_source, encoding="utf-8")

builder_source = r'''using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace Gta67.Editor
{
    public static class AndroidBuilder
    {
        [MenuItem("Gta67/Build Android APK")]
        public static void Build()
        {
            try
            {
                EditorUserBuildSettings.SwitchActiveBuildTarget(
                    BuildTargetGroup.Android, BuildTarget.Android);

                PlayerSettings.companyName = "Gta67";
                PlayerSettings.productName = "Gta67";
                PlayerSettings.SetApplicationIdentifier(
                    BuildTargetGroup.Android, "com.gta67.mobile");
                PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;
                PlayerSettings.Android.minSdkVersion = AndroidSdkVersions.AndroidApiLevel23;
                PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
                PlayerSettings.SetScriptingBackend(
                    BuildTargetGroup.Android, ScriptingImplementation.IL2CPP);
                EditorUserBuildSettings.buildAppBundle = false;

                var scenes = EditorBuildSettings.scenes
                    .Where(scene => scene.enabled)
                    .Select(scene => scene.path)
                    .ToArray();

                if (scenes.Length == 0)
                    throw new InvalidOperationException(
                        "No enabled scenes in EditorBuildSettings.");

                var output = Path.GetFullPath(
                    Path.Combine(Application.dataPath, "../Build/Gta67-Android.apk"));
                Directory.CreateDirectory(Path.GetDirectoryName(output));

                var options = new BuildPlayerOptions
                {
                    scenes = scenes,
                    locationPathName = output,
                    target = BuildTarget.Android,
                    options = BuildOptions.None
                };

                BuildReport report = BuildPipeline.BuildPlayer(options);
                if (report.summary.result != BuildResult.Succeeded)
                    throw new InvalidOperationException(
                        "Android build failed: " + report.summary.result +
                        " (" + report.summary.totalErrors + " errors).");

                Debug.Log("Gta67 APK created: " + output);
                EditorApplication.Exit(0);
            }
            catch (Exception exception)
            {
                Debug.LogException(exception);
                EditorApplication.Exit(1);
            }
        }
    }
}
'''
(editor / "Gta67AndroidBuilder.cs").write_text(builder_source, encoding="utf-8")

print("Android preparation completed.")
print("Package: com.gta67.mobile")
print("Architecture: ARM64 / IL2CPP")
print("Landscape, mobile frame cap 60 FPS, mobile physics rate 30 Hz.")
