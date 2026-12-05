--[[
JamNova: read-only performance and hygiene audit of one container.
Run with execute_luau, datamodel_type = "Edit". Changes nothing.

Roblox does not expose triangle counts at edit time, so mesh cost is judged from the prep
manifests (bin/jamnova list). This audit covers what the DataModel can show: how much is being
drawn, how much is unique, and the usual set-dressing mistakes.
]]
local ROOT_PATH = "Workspace.JamNova_REPLACE"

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

local root = resolve(ROOT_PATH)
assert(root, "perf_audit: nothing at " .. ROOT_PATH)

local parts, meshParts, unanchored, transparent, smallShadowCasters = 0, 0, 0, 0, 0
local preciseCollision, collidableDecor, lights, shadowLights, surfaceAppearances = 0, 0, 0, 0, 0
local meshUse: { [string]: number } = {}
local textures: { [string]: boolean } = {}

for index, inst in root:GetDescendants() do
	if inst:IsA("BasePart") then
		parts += 1
		if not inst.Anchored then
			unanchored += 1
		end
		if inst.Transparency > 0 and inst.Transparency < 1 then
			transparent += 1
		end
		if inst.CastShadow and inst.Size.Magnitude < 3 then
			smallShadowCasters += 1
		end
		if inst:IsA("MeshPart") then
			meshParts += 1
			meshUse[inst.MeshId] = (meshUse[inst.MeshId] or 0) + 1
			if inst.TextureID ~= "" then
				textures[inst.TextureID] = true
			end
			if inst.CollisionFidelity == Enum.CollisionFidelity.PreciseConvexDecomposition then
				preciseCollision += 1
			end
			if inst.CanCollide and inst.Size.Magnitude < 2 then
				collidableDecor += 1
			end
		end
	elseif inst:IsA("Light") then
		lights += 1
		if inst.Shadows then
			shadowLights += 1
		end
	elseif inst:IsA("SurfaceAppearance") then
		surfaceAppearances += 1
		if inst.ColorMap ~= "" then
			textures[inst.ColorMap] = true
		end
	end
	if index % 2000 == 0 then
		task.wait()
	end
end

local uniqueMeshes, singles = 0, 0
for _, count in meshUse do
	uniqueMeshes += 1
	if count == 1 then
		singles += 1
	end
end
local uniqueTextures = 0
for _ in textures do
	uniqueTextures += 1
end

local findings = {}
local function flag(condition: boolean, message: string)
	if condition then
		table.insert(findings, message)
	end
end
flag(unanchored > 0, unanchored .. " unanchored parts: static scenery should be anchored")
flag(uniqueMeshes > 60, uniqueMeshes .. " unique meshes: reuse more, aim for under 40 in one area")
flag(meshParts > 0 and singles / math.max(uniqueMeshes, 1) > 0.6, "most meshes are used once: the scene will read as a jumble and batch poorly")
flag(transparent > 150, transparent .. " semi-transparent parts: overdraw is expensive on phones")
flag(smallShadowCasters > 200, smallShadowCasters .. " small parts cast shadows: turn CastShadow off on clutter")
flag(preciseCollision > 20, preciseCollision .. " meshes use precise collision: use Hull or Box for props")
flag(collidableDecor > 100, collidableDecor .. " tiny meshes are collidable: disable CanCollide/CanQuery/CanTouch on decoration")
flag(shadowLights > 12, shadowLights .. " shadow-casting lights: keep shadows for a few key lights")
flag(uniqueTextures > 40, uniqueTextures .. " unique textures: share materials or use flat colours")

return {
	root = root:GetFullName(),
	parts = parts,
	meshParts = meshParts,
	uniqueMeshes = uniqueMeshes,
	meshesUsedOnce = singles,
	uniqueTextures = uniqueTextures,
	surfaceAppearances = surfaceAppearances,
	lights = lights,
	shadowLights = shadowLights,
	semiTransparentParts = transparent,
	streamingEnabled = workspace.StreamingEnabled,
	findings = findings,
	pass = #findings == 0,
}
