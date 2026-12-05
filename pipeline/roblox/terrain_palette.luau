--[[
JamNova: tint terrain materials to the style bible's swatches.
Run with execute_luau, datamodel_type = "Edit".

Terrain colours are GLOBAL to the place. The script returns the previous colours; keep them in
worlds/<slug>/log.md so the change can be reversed (run again with those values).
]]
local COLORS = {
	Grass = "#7FB069",
	Sand = "#F2D79B",
	Rock = "#8D8A86",
	Ground = "#9A7B4F",
}

local terrain = game:GetService("Workspace").Terrain
local before, skipped = {}, {}
for name, hex in COLORS do
	local ok, material = pcall(function()
		return (Enum.Material :: any)[name]
	end)
	if ok and material then
		local okColor, err = pcall(function()
			before[name] = "#" .. terrain:GetMaterialColor(material):ToHex()
			terrain:SetMaterialColor(material, Color3.fromHex(hex))
		end)
		if not okColor then
			table.insert(skipped, name .. ": " .. tostring(err))
		end
	else
		table.insert(skipped, name .. ": not a terrain material")
	end
end
game:GetService("ChangeHistoryService"):SetWaypoint("JamNova: terrain palette")
return { before = before, skipped = skipped }
