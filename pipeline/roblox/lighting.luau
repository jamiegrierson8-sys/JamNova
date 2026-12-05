--[[
JamNova: apply (or undo) a stylised lighting preset.
Run with execute_luau, datamodel_type = "Edit".

Lighting is GLOBAL to the place: it changes how everything looks, for everyone in a Team
Create session. Tell the user before applying. The first apply stores the previous Lighting
values in an attribute so MODE = "restore" puts them back; the preset's own effects are named
JamNova_* and removed on restore. Existing effects the user made are left alone, so if the
result looks doubled, check for their ColorCorrection / Bloom / Atmosphere.

Every property is set through pcall, so a property renamed in a future Studio release is
reported in `skipped` instead of aborting half-way.
]]
local MODE = "apply" -- "apply" | "restore" | "list"
local PRESET = "golden_hour"
local SKY_HEX = nil -- optional override for fog/atmosphere colour, e.g. "#F6C9A0" from the bible

local Lighting = game:GetService("Lighting")
local HttpService = game:GetService("HttpService")

local PRESETS = {
	golden_hour = {
		lighting = { ClockTime = 17.4, GeographicLatitude = 28, Brightness = 2.6, ExposureCompensation = 0.1,
			Ambient = "#5B5470", OutdoorAmbient = "#8C7FA6", ColorShift_Top = "#FFC98A",
			EnvironmentDiffuseScale = 0.7, EnvironmentSpecularScale = 0.5, ShadowSoftness = 0.25 },
		atmosphere = { Density = 0.32, Offset = 0.2, Color = "#F6C9A0", Decay = "#C96F4A", Glare = 0.35, Haze = 1.6 },
		grade = { Brightness = 0.02, Contrast = 0.12, Saturation = 0.18, TintColor = "#FFF3E6" },
		bloom = { Intensity = 0.55, Size = 28, Threshold = 1.6 },
		sunrays = { Intensity = 0.09, Spread = 0.7 },
	},
	bright_midday = {
		lighting = { ClockTime = 13.2, GeographicLatitude = 35, Brightness = 3, ExposureCompensation = 0,
			Ambient = "#6E7A8C", OutdoorAmbient = "#9FB4C8", ColorShift_Top = "#FFF6E0",
			EnvironmentDiffuseScale = 0.8, EnvironmentSpecularScale = 0.6, ShadowSoftness = 0.15 },
		atmosphere = { Density = 0.26, Offset = 0.15, Color = "#CFE6F5", Decay = "#8FB7D9", Glare = 0.15, Haze = 1.0 },
		grade = { Brightness = 0.03, Contrast = 0.08, Saturation = 0.22, TintColor = "#FFFFFF" },
		bloom = { Intensity = 0.4, Size = 24, Threshold = 1.9 },
		sunrays = { Intensity = 0.04, Spread = 0.5 },
	},
	overcast_soft = {
		lighting = { ClockTime = 11, GeographicLatitude = 45, Brightness = 1.6, ExposureCompensation = 0.15,
			Ambient = "#8A8F99", OutdoorAmbient = "#A9AFB8", ColorShift_Top = "#E8ECF2",
			EnvironmentDiffuseScale = 1, EnvironmentSpecularScale = 0.3, ShadowSoftness = 0.8 },
		atmosphere = { Density = 0.42, Offset = 0.05, Color = "#C9CFD6", Decay = "#9AA3AD", Glare = 0, Haze = 2.2 },
		grade = { Brightness = 0.02, Contrast = 0.05, Saturation = 0.05, TintColor = "#F2F6FA" },
		bloom = { Intensity = 0.25, Size = 20, Threshold = 2.2 },
	},
	dusk_magic = {
		lighting = { ClockTime = 18.6, GeographicLatitude = 20, Brightness = 1.8, ExposureCompensation = 0.25,
			Ambient = "#4B3F73", OutdoorAmbient = "#6A5A9C", ColorShift_Top = "#FF9EC4",
			EnvironmentDiffuseScale = 0.6, EnvironmentSpecularScale = 0.6, ShadowSoftness = 0.4 },
		atmosphere = { Density = 0.38, Offset = 0.3, Color = "#B58BD6", Decay = "#5A3E8C", Glare = 0.5, Haze = 2.0 },
		grade = { Brightness = 0.0, Contrast = 0.15, Saturation = 0.25, TintColor = "#F5E9FF" },
		bloom = { Intensity = 0.8, Size = 34, Threshold = 1.3 },
		sunrays = { Intensity = 0.12, Spread = 0.9 },
	},
	moonlit_night = {
		lighting = { ClockTime = 23.5, GeographicLatitude = 30, Brightness = 1.2, ExposureCompensation = 0.6,
			Ambient = "#2B3350", OutdoorAmbient = "#3E4A73", ColorShift_Top = "#A9C4FF",
			EnvironmentDiffuseScale = 0.5, EnvironmentSpecularScale = 0.7, ShadowSoftness = 0.5 },
		atmosphere = { Density = 0.3, Offset = 0.1, Color = "#2E3A66", Decay = "#141A33", Glare = 0.1, Haze = 1.2 },
		grade = { Brightness = 0.0, Contrast = 0.1, Saturation = -0.05, TintColor = "#DCE6FF" },
		bloom = { Intensity = 0.9, Size = 30, Threshold = 1.1 },
	},
}

local EFFECTS = {
	atmosphere = { class = "Atmosphere", name = "JamNova_Atmosphere" },
	grade = { class = "ColorCorrectionEffect", name = "JamNova_Grade" },
	bloom = { class = "BloomEffect", name = "JamNova_Bloom" },
	sunrays = { class = "SunRaysEffect", name = "JamNova_SunRays" },
}

if MODE == "list" then
	local names = {}
	for name in PRESETS do
		table.insert(names, name)
	end
	table.sort(names)
	return names
end

local skipped = {}
local function decode(value: any): any
	if type(value) == "string" and string.sub(value, 1, 1) == "#" then
		return Color3.fromHex(value)
	end
	return value
end
local function encode(value: any): any
	if typeof(value) == "Color3" then
		return "#" .. value:ToHex()
	end
	return value
end
local function set(instance: Instance, property: string, value: any)
	local ok, err = pcall(function()
		(instance :: any)[property] = decode(value)
	end)
	if not ok then
		table.insert(skipped, instance.ClassName .. "." .. property .. ": " .. tostring(err))
	end
end

if MODE == "restore" then
	local saved = Lighting:GetAttribute("JamNovaLightingBackup")
	assert(saved, "lighting: no JamNova backup on this place")
	for property, value in HttpService:JSONDecode(saved) do
		set(Lighting, property, value)
	end
	for _, effect in EFFECTS do
		local existing = Lighting:FindFirstChild(effect.name)
		if existing then
			existing:Destroy()
		end
	end
	Lighting:SetAttribute("JamNovaLightingBackup", nil)
	Lighting:SetAttribute("JamNovaLightingPreset", nil)
	game:GetService("ChangeHistoryService"):SetWaypoint("JamNova: restore lighting")
	return { restored = true, skipped = skipped }
end

local preset = PRESETS[PRESET]
assert(preset, "lighting: unknown preset " .. tostring(PRESET))

if not Lighting:GetAttribute("JamNovaLightingBackup") then
	local backup = {}
	for property in preset.lighting do
		local ok, value = pcall(function()
			return (Lighting :: any)[property]
		end)
		if ok then
			backup[property] = encode(value)
		end
	end
	Lighting:SetAttribute("JamNovaLightingBackup", HttpService:JSONEncode(backup))
end

for property, value in preset.lighting do
	set(Lighting, property, value)
end
for key, effect in EFFECTS do
	local settings = preset[key]
	local existing = Lighting:FindFirstChild(effect.name)
	if settings then
		local instance = existing or Instance.new(effect.class)
		instance.Name = effect.name
		for property, value in settings do
			if key == "atmosphere" and property == "Color" and SKY_HEX then
				value = SKY_HEX
			end
			set(instance, property, value)
		end
		instance.Parent = Lighting
	elseif existing then
		existing:Destroy()
	end
end
Lighting:SetAttribute("JamNovaLightingPreset", PRESET)
game:GetService("ChangeHistoryService"):SetWaypoint("JamNova: lighting " .. PRESET)
return { applied = PRESET, skipped = skipped }
