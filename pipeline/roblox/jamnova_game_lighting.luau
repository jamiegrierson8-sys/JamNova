--[[
JamNova game lighting (C85, 2026-12-09): bright, colourful, clean, soft shadows.
Run with execute_luau (datamodel_type "Edit"), or paste into the Studio command bar.
It sets the existing Lighting properties and the effects the place already has; it creates the
effects only if they are missing. The settings it replaced are kept in the private place under
ServerStorage.JamNovaArchive.LightingBefore_C85, and the result under
ServerStorage["JamNovaLighting_C85 (current game lighting)"].
Lighting.Technology cannot be set from a script: set it in the Properties panel (Future is
recommended for the soft shadows and lit interiors seen in the tests).
]]
local L = game:GetService("Lighting")
local function effect(class, name)
	local e = L:FindFirstChild(name)
	if not e then e = Instance.new(class) e.Name = name e.Parent = L end
	return e
end

L.ClockTime = 14.5
L.GeographicLatitude = 35
L.Brightness = 2.2
L.Ambient = Color3.fromRGB(160, 152, 146) -- indoor fill: warm, so rooms stay bright
L.OutdoorAmbient = Color3.fromRGB(168, 168, 184) -- outdoor shadow fill: soft, slightly cool
L.ColorShift_Top = Color3.fromRGB(255, 246, 232) -- a hint of warm sun
L.ColorShift_Bottom = Color3.fromRGB(0, 0, 0)
L.EnvironmentDiffuseScale = 0.45
L.EnvironmentSpecularScale = 0.2 -- painted highlights carry the shine, not reflections
L.ExposureCompensation = 0
L.GlobalShadows = true
L.ShadowSoftness = 0.35

local A = effect("Atmosphere", "Atmosphere")
A.Density = 0.22 A.Offset = 0.1 A.Glare = 0 A.Haze = 0
A.Color = Color3.fromRGB(205, 222, 245) A.Decay = Color3.fromRGB(150, 180, 230)

local B = effect("BloomEffect", "Bloom")
B.Enabled = true B.Intensity = 0.45 B.Size = 22 B.Threshold = 1.5 -- Neon glows, white surfaces do not

local CC = effect("ColorCorrectionEffect", "ColorCorrection")
CC.Enabled = true CC.Brightness = 0.02 CC.Contrast = 0.06 CC.Saturation = 0.1
CC.TintColor = Color3.fromRGB(255, 252, 247)

local SR = effect("SunRaysEffect", "SunRays")
SR.Enabled = true SR.Intensity = 0.04 SR.Spread = 0.6

-- the place's near-field depth-of-field blur is switched off (it softened painted detail)
local dof = L:FindFirstChild("hatchingBlur")
if dof then dof.Enabled = false end
return "JamNova game lighting applied"
