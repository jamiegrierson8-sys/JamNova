--[[
JamNova: scatter clones of one template over the ground.
Run with execute_luau, datamodel_type = "Edit". Fill in CONFIG.

Seeded (same SEED = same layout), raycast to whatever is underneath, random yaw and scale,
minimum spacing, slope limit, keep-out zones, and denser toward the centre when BIAS < 1.
Clones are decoration by default: anchored, no collision, no touch/query, so hundreds stay cheap.
]]
local TEMPLATE_PATH = "Workspace.JamNova_REPLACE.Props.REPLACE"
local PARENT_PATH = "Workspace.JamNova_REPLACE.Foliage"
local CENTER = Vector3.new(0, 0, 0)
local RADIUS = 60
local COUNT = 40
local SEED = 1
local MIN_SPACING = 4
local SCALE_MIN, SCALE_MAX = 0.85, 1.2
local MAX_SLOPE_DEGREES = 35
local SINK = 0.15 -- push slightly into the ground so bases never float
local BIAS = 0.7 -- 1 = even spread, lower = clustered toward CENTER
local COLLIDABLE = false
local KEEP_OUT = {} -- e.g. { { position = Vector3.new(0, 0, 0), radius = 12 } } for paths and spawns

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

local template = resolve(TEMPLATE_PATH)
local parent = resolve(PARENT_PATH)
assert(template, "scatter: template not found at " .. TEMPLATE_PATH)
assert(parent, "scatter: parent not found at " .. PARENT_PATH)

local function makeClone(): Model
	local clone = template:Clone()
	if clone:IsA("Model") then
		return clone
	end
	local model = Instance.new("Model")
	model.Name = clone.Name
	clone.Parent = model
	model.PrimaryPart = clone :: BasePart
	return model
end

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.FilterDescendantsInstances = { parent, template }

local rng = Random.new(SEED)
local placed: { Vector3 } = {}
local made = 0
local attempts = 0
local batch = Instance.new("Folder")
batch.Name = template.Name .. "_scatter_" .. SEED

while made < COUNT and attempts < COUNT * 25 do
	attempts += 1
	local angle = rng:NextNumber(0, math.pi * 2)
	local distance = RADIUS * (rng:NextNumber() ^ BIAS)
	local origin = CENTER + Vector3.new(math.cos(angle) * distance, 500, math.sin(angle) * distance)
	local hit = workspace:Raycast(origin, Vector3.new(0, -1000, 0), params)
	if hit then
		local ok = math.deg(math.acos(math.clamp(hit.Normal.Y, -1, 1))) <= MAX_SLOPE_DEGREES
		if ok then
			for _, zone in KEEP_OUT do
				if (Vector3.new(hit.Position.X, zone.position.Y, hit.Position.Z) - zone.position).Magnitude < zone.radius then
					ok = false
					break
				end
			end
		end
		if ok then
			for _, other in placed do
				if (other - hit.Position).Magnitude < MIN_SPACING then
					ok = false
					break
				end
			end
		end
		if ok then
			local clone = makeClone()
			clone:ScaleTo(clone:GetScale() * rng:NextNumber(SCALE_MIN, SCALE_MAX))
			clone:PivotTo(CFrame.new(hit.Position) * CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0))
			local boxCFrame, boxSize = clone:GetBoundingBox()
			local bottom = boxCFrame.Position.Y - boxSize.Y / 2
			clone:PivotTo(clone:GetPivot() + Vector3.new(0, hit.Position.Y - bottom - SINK, 0))
			for _, inst in clone:GetDescendants() do
				if inst:IsA("BasePart") then
					inst.Anchored = true
					inst.CanCollide = COLLIDABLE
					inst.CanTouch = false
					inst.CanQuery = COLLIDABLE
					inst.CastShadow = inst.Size.Magnitude > 6
				end
			end
			clone.Parent = batch
			table.insert(placed, hit.Position)
			made += 1
			if made % 50 == 0 then
				task.wait()
			end
		end
	end
end

batch.Parent = parent
game:GetService("ChangeHistoryService"):SetWaypoint("JamNova: scatter " .. template.Name)
return { placed = made, attempts = attempts, folder = batch:GetFullName() }
