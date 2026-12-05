--[[
JamNova: normalise an imported model against its prep manifest.

Run through the Roblox Studio MCP `execute_luau` tool (datamodel_type = "Edit") after an
asset has been inserted. Replace the three CONFIG values first.

  TARGET_PATH   path to the inserted Model or MeshPart
  SIZE          `roblox_size_studs` from assets/roblox-ready/<slug>/<slug>.manifest.json
  GROUND_Y      world Y the asset's base should rest on

It rescales uniformly so the largest axis matches the manifest (import scale differs
between .fbx and .glb and between Importer presets), rests the base on GROUND_Y, anchors
every part and applies sensible static-prop defaults. Returns a summary table.
]]
local TARGET_PATH = "Workspace.REPLACE_ME"
local SIZE = Vector3.new(0, 0, 0) -- manifest.roblox_size_studs  (X, Y, Z)
local GROUND_Y = 0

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
assert(target, "fit_to_manifest: nothing at " .. TARGET_PATH)
assert(SIZE.Magnitude > 0, "fit_to_manifest: fill SIZE from the manifest")

local model: Model
if target:IsA("Model") then
	model = target
else
	model = Instance.new("Model")
	model.Name = target.Name
	model.Parent = target.Parent
	target.Parent = model
end

local before = model:GetExtentsSize()
local wanted = math.max(SIZE.X, SIZE.Y, SIZE.Z)
local current = math.max(before.X, before.Y, before.Z)
local factor = wanted / current
if math.abs(factor - 1) > 0.01 then
	model:ScaleTo(model:GetScale() * factor)
end

local cf, size = model:GetBoundingBox()
model:PivotTo(model:GetPivot() + Vector3.new(0, GROUND_Y - (cf.Position.Y - size.Y / 2), 0))

local parts = 0
for _, inst in model:GetDescendants() do
	if inst:IsA("BasePart") then
		parts += 1
		inst.Anchored = true
		inst.CastShadow = true
		if inst:IsA("MeshPart") then
			inst.CollisionFidelity = Enum.CollisionFidelity.Hull
			inst.RenderFidelity = Enum.RenderFidelity.Automatic
		end
	end
end
model:SetAttribute("JamNovaFitted", true)

local after = model:GetExtentsSize()
return {
	target = model:GetFullName(),
	scaleFactor = factor,
	sizeBefore = tostring(before),
	sizeAfter = tostring(after),
	parts = parts,
}
