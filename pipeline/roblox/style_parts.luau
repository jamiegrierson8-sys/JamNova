--[[
JamNova: transparency, collision and optional colour or material for a multi-part model, by part name.

Run through the Roblox Studio MCP `execute_luau` tool (datamodel_type = "Edit") after a model
exported with `jamnova prep --keep-parts` has been inserted, or paste it into the command bar.
Replace TARGET_PATH first; edit STYLES for other assets.

Sets what the importer cannot be trusted to keep: the glass see-through, collision on the body
only, and (optionally) a colour or material per part. A style without `color` leaves the part's
colour and texture alone, which is what a textured asset wants. Returns a summary table.

The table below is for `gaming-pc` version 4 (pipeline/blender/builds/gaming_pc.py), which is
textured from one atlas. Parts are matched by full name, then by the letters before the first
underscore ("Glow_Fan_Rings" -> "Glow"). Never run in Studio yet: check the result.
]]
local TARGET_PATH = "Workspace.REPLACE_ME"
local DEFAULT_MATERIAL = Enum.Material.SmoothPlastic

local STYLES = {
	Case_Shell = { collide = true },
	Glass = { color = "#141C2B", transparency = 0.7, castShadow = false },
	-- The light parts are painted. To make them emit, add `material = Enum.Material.Neon` here
	-- (untested: Neon may ignore the texture, in which case give each Glow part a `color`).
	Glow = { castShadow = false },
}
local DEFAULT_STYLE = {} -- every other part: keep its look, no collision

local function resolve(path: string): Instance?
	local node: Instance = game
	for segment in string.gmatch(path, "[^%.]+") do
		if segment ~= "game" then
			local child = node:FindFirstChild(segment)
			if not child then
				return nil
			end
			node = child
		end
	end
	return node
end

local target = resolve(TARGET_PATH)
assert(target, "style_parts: nothing at " .. TARGET_PATH)

local styled, defaulted = {}, {}
local candidates = target:GetDescendants()
table.insert(candidates, target)
for _, inst in candidates do
	if inst:IsA("BasePart") then
		local named = STYLES[inst.Name] or STYLES[string.match(inst.Name, "^%a+") or ""]
		local style = named or DEFAULT_STYLE
		if style.color then
			inst.Color = Color3.fromHex(style.color)
		end
		inst.Material = style.material or DEFAULT_MATERIAL
		inst.Transparency = style.transparency or 0
		inst.CastShadow = style.castShadow ~= false
		inst.CanCollide = style.collide == true
		inst.CanTouch = style.collide == true
		inst.CanQuery = style.collide == true
		if inst:IsA("MeshPart") and style.collide then
			inst.CollisionFidelity = Enum.CollisionFidelity.Box
		end
		table.insert(if named then styled else defaulted, inst.Name)
	end
end

game:GetService("ChangeHistoryService"):SetWaypoint("JamNova: style parts")

return {
	target = target:GetFullName(),
	styled = styled,
	defaulted = defaulted,
}
