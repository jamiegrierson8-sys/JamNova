--[[
Creator house builder (C77). Kept in the place as ModuleScript `ServerStorage.CreatorHouseTools.House`.

    local House = require(game.ServerStorage.CreatorHouseTools.House)
    local house = House.build({ parent = workspace.CreatorHouse.House, origin = CFrame.new(0, 0, -200),
                                stage = 1, kit = game.ServerStorage.CreatorHouseTools.HouseKit, name = "CreatorHouse" })
    House.setStage(house, 2)          -- the kitchen wing appears, the left wall becomes a doorway
    House.setStage(house, 3)          -- and the vlogging room

Sizes, groups and module interfaces: art/production/creator-house/STANDARDS.md (House) and HOUSE.md.
The house's origin is the middle of the recording room's floor at ground level; its front faces -Z;
seen from the front the kitchen is on the left, which is +X, and the vlogging room on the right, -X. Big plain Parts carry tiling painted textures; the
kit's painted meshes (windows, doors, porch) are cloned into the openings. Every group is built once;
a stage is a set of groups, and the groups a stage does not use are parked in ServerStorage.
]]

local House = {}

local TEX = {
	siding = { id = "rbxassetid://109006536188581", u = 4, v = 4, tint = Color3.fromRGB(212, 210, 214) },
	stone = { id = "rbxassetid://137695010621667", u = 4, v = 4 },
	shingles = { id = "rbxassetid://106353623623636", u = 4, v = 4, tint = Color3.fromRGB(205, 210, 225) },
	oak = { id = "rbxassetid://117962822888812", u = 8, v = 4, tint = Color3.fromRGB(158, 176, 216) },
	birch = { id = "rbxassetid://135594112279009", u = 8, v = 4, tint = Color3.fromRGB(214, 220, 240) },
	deck = { id = "rbxassetid://72912002280376", u = 8, v = 4, tint = Color3.fromRGB(172, 190, 226) },
	tiles = { id = "rbxassetid://93313481235537", u = 4, v = 4, tint = Color3.fromRGB(226, 226, 232) },
	plaster = { id = "rbxassetid://89816078049653", u = 8, v = 8 },
	carpet = { id = "rbxassetid://105369647325732", u = 4, v = 4 },
}
House.TEX = TEX

local rgb = Color3.fromRGB
local COL = {
	trim = rgb(230, 227, 222),
	siding = rgb(239, 227, 200),
	timber = rgb(201, 142, 78),
	stone = rgb(154, 148, 140),
	ridge = rgb(62, 78, 99),
	ceiling = rgb(212, 209, 204),
	recording = rgb(208, 199, 184),      -- warm white
	accent = rgb(52, 96, 104),           -- the deep teal wall behind the desk
	kitchen = rgb(226, 208, 164),        -- butter
	vlog = rgb(186, 204, 186),           -- pale sage
	sun = rgb(255, 214, 150),
	floorTint = rgb(225, 225, 225),      -- floors come out bright in the place's lighting
}
House.COL = COL

House.STAGES = {
	[1] = { "Core", "SideLeft_Wall", "SideRight_Wall" },
	[2] = { "Core", "SideLeft_Doorway", "Kitchen", "SideRight_Wall" },
	[3] = { "Core", "SideLeft_Doorway", "Kitchen", "SideRight_Doorway", "Vlog" },
}
House.GROUPS = { "Core", "SideLeft_Wall", "SideLeft_Doorway", "SideRight_Wall", "SideRight_Doorway", "Kitchen", "Vlog" }

local FLOOR = 1            -- floor level above the ground
local SLOPE = 0.5          -- main roofs: 1 in 2
local FACES = Enum.NormalId:GetEnumItems()

-- ---------------------------------------------------------------- small tools

local Builder = {}
Builder.__index = Builder

function Builder:part(group, name, size, cf, color, class)
	local p = Instance.new(class or "Part")
	p.Name = name
	p.Anchored = true
	p.Size = size
	p.CFrame = self.origin * cf
	p.Color = color or COL.trim
	p.Material = Enum.Material.Plastic
	p.MaterialVariant = "CreatorHouseMatte"
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = group
	return p
end

-- A box given by its extents in the house's own coordinates.
function Builder:box(group, name, x0, x1, y0, y1, z0, z1, color)
	return self:part(group, name, Vector3.new(x1 - x0, y1 - y0, z1 - z0),
		CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), color)
end

-- The face of `p` that looks most nearly along `dir` (a direction in the house's coordinates).
function Builder:face(p, dir)
	local world = self.origin:VectorToWorldSpace(dir)
	local best, score = nil, -2
	for _, f in ipairs(FACES) do
		local d = p.CFrame:VectorToWorldSpace(Vector3.FromNormalId(f)):Dot(world)
		if d > score then best, score = f, d end
	end
	return best
end

-- Lay a tiling texture on the face of `p` that looks along `dir`.
function Builder:skin(p, dir, tex, tint)
	local t = Instance.new("Texture")
	t.Name = "Skin"
	t.Texture = tex.id
	t.StudsPerTileU = tex.u
	t.StudsPerTileV = tex.v
	t.Face = self:face(p, dir)
	tint = tint or tex.tint
	if tint then t.Color3 = tint end
	t.Parent = p
	return t
end

-- A wall with openings, as plain boxes.
--   axis "x": it runs along X from a0 to a1 and occupies Z c0..c1;  axis "z": along Z, occupying X c0..c1.
--   openings: { { at = centre along the axis, w = width, y = bottom, h = height }, ... }
--   skins:    { { dir = Vector3, tex = TEX.x, tint = Color3 }, ... }   a texture for each face that needs one
--   skirt:    { Vector3, ... }  faces that get a skirting board (inside faces), from FLOOR
function Builder:wall(group, name, axis, a0, a1, c0, c1, y0, y1, openings, skins, skirt)
	openings = openings or {}
	table.sort(openings, function(p, q) return p.at < q.at end)
	local n = 0
	local function piece(lo, hi, ylo, yhi, floorPiece)
		if hi - lo < 0.01 or yhi - ylo < 0.01 then return end
		n += 1
		local p
		if axis == "x" then
			p = self:box(group, name .. "_" .. n, lo, hi, ylo, yhi, c0, c1, COL.trim)
		else
			p = self:box(group, name .. "_" .. n, c0, c1, ylo, yhi, lo, hi, COL.trim)
		end
		for _, s in ipairs(skins or {}) do self:skin(p, s.dir, s.tex, s.tint) end
		if floorPiece and skirt then
			for _, dir in ipairs(skirt) do
				local t, h = 0.14, 0.55
				local q
				if axis == "x" then
					local z = dir.Z > 0 and c1 or c0
					q = self:box(group, name .. "_Skirt", lo, hi, FLOOR, FLOOR + h, math.min(z, z + dir.Z * t), math.max(z, z + dir.Z * t), COL.trim)
				else
					local x = dir.X > 0 and c1 or c0
					q = self:box(group, name .. "_Skirt", math.min(x, x + dir.X * t), math.max(x, x + dir.X * t), FLOOR, FLOOR + h, lo, hi, COL.trim)
				end
				q.CastShadow = false
			end
		end
	end
	local cursor = a0
	for _, o in ipairs(openings) do
		local lo, hi = o.at - o.w / 2, o.at + o.w / 2
		piece(cursor, lo, y0, y1, true)
		piece(lo, hi, y0, o.y, o.y > FLOOR + 0.01)
		piece(lo, hi, o.y + o.h, y1, false)
		cursor = hi
	end
	piece(cursor, a1, y0, y1, true)
end

-- One slope of a roof. `a` and `b` are the two ends of the ridge line on the slab's UNDERSIDE; the slab
-- hangs down towards `down` (a level unit vector) for a level distance `run`, then `over` more as the eave.
function Builder:slope(group, name, a, b, down, run, slope, opts)
	opts = opts or {}
	local t = opts.thick or 0.6
	local over = opts.over == nil and 2.0 or opts.over
	local past = opts.past or 0.3
	local dirAB = (b - a).Unit
	a = a - dirAB * (opts.overA or 0)
	b = b + dirAB * (opts.overB or 0)
	local len = math.sqrt(1 + slope * slope)
	local up = (-down + Vector3.new(0, slope, 0)) / len             -- up the slope
	local normal = (down * slope + Vector3.new(0, 1, 0)) / len      -- out of the roof
	local x = normal:Cross(up)
	local length = (run + over) * len + past
	local centre = (a + b) / 2 + up * (past - length / 2) + normal * (t / 2)
	local p = self:part(group, name, Vector3.new((b - a).Magnitude, t, length),
		CFrame.fromMatrix(centre, x, normal, up), COL.trim)
	self:skin(p, normal, TEX.shingles)
	return p
end

-- A gable (the triangle of wall under a roof whose ridge runs along X): two wedges on a wall that
-- occupies X x0..x1, spanning Z -half..half, from y up by `rise`. `out` is +1 or -1: the outside is that way along X.
function Builder:gable(group, name, x0, x1, half, y, rise, out, innerTint)
	for i, sign in ipairs({ -1, 1 }) do
		local cf = CFrame.new((x0 + x1) / 2, y + rise / 2, sign * half / 2)
		if sign > 0 then cf = cf * CFrame.Angles(0, math.pi, 0) end
		local w = self:part(group, name .. "_" .. i, Vector3.new(x1 - x0, rise, half), cf, COL.trim, "WedgePart")
		self:skin(w, Vector3.new(out, 0, 0), TEX.siding)
		if innerTint then self:skin(w, Vector3.new(-out, 0, 0), TEX.plaster, innerTint) end
	end
end

-- A kit module (a painted mesh Model) set at `cf` in the house's coordinates. Missing modules are skipped.
function Builder:module(group, moduleName, cf, name)
	if not self.kit then return nil end
	local src = self.kit:FindFirstChild(moduleName, true)
	if not src then
		self.missing[moduleName] = true
		return nil
	end
	local m = src:Clone()
	m.Name = name or moduleName
	m:PivotTo(self.origin * cf)
	m.Parent = group
	return m
end

-- Faces `out` (a level unit vector): the kit's outside (-Y in the asset) is the Model's -Z.
local function facing(pos, out)
	return CFrame.lookAt(pos, pos + out)
end

function Builder:window(group, x, y, z, out, name, withBox)
	local cf = facing(Vector3.new(x, y, z), out)
	self:module(group, "Window", cf, name or "Window")
	if withBox then self:module(group, "WindowBox", cf, (name or "Window") .. "Box") end
end

-- A place: where a piece of equipment is set. `model:PivotTo(place.WorldCFrame)` puts it there.
function Builder:place(group, name, cf, note)
	local holder = group:FindFirstChild("Places")
	if not holder then
		holder = Instance.new("Part")
		holder.Name = "Places"
		holder.Anchored = true
		holder.CanCollide = false
		holder.CanQuery = false
		holder.Transparency = 1
		holder.Size = Vector3.new(1, 1, 1)
		holder.CFrame = self.origin
		holder.Parent = group
	end
	local a = Instance.new("Attachment")
	a.Name = name
	if note then a:SetAttribute("Note", note) end
	a.Parent = holder
	a.CFrame = cf
	return a
end

function Builder:lamp(group, name, x, y, z, range, brightness)
	local p = self:part(group, name, Vector3.new(0.35, 2.2, 2.2), CFrame.new(x, y, z) * CFrame.Angles(0, 0, math.pi / 2), rgb(255, 240, 214), "Part")
	p.Shape = Enum.PartType.Cylinder
	p.Material = Enum.Material.Neon
	p.MaterialVariant = ""
	p.CastShadow = false
	local l = Instance.new("PointLight")
	l.Range = range or 26
	l.Brightness = brightness or 0.16
	l.Color = COL.sun
	l.Shadows = false
	l.Parent = p
	return p
end

local function folder(parent, name)
	local f = Instance.new("Model")
	f.Name = name
	f.Parent = parent
	return f
end

local V = Vector3.new
local NX, PX, NZ, PZ = V(-1, 0, 0), V(1, 0, 0), V(0, 0, -1), V(0, 0, 1)

-- ---------------------------------------------------------------- the recording room (always there)

function Builder:core(house)
	local g = folder(house, "Core")
	local shell, roof = folder(g, "Shell"), folder(g, "Roof")
	local TOP = 15

	local floor = self:box(shell, "Floor", -20, 20, 0, FLOOR, -18, 18, COL.stone)
	self:skin(floor, V(0, 1, 0), TEX.oak)

	local inside = function(dir, tint) return { dir = dir, tex = TEX.plaster, tint = tint or COL.recording } end
	local outside = function(dir) return { dir = dir, tex = TEX.siding } end

	-- front wall: the door in the middle, a window each side clear of the porch
	self:wall(shell, "Front", "x", -21, 21, -19, -18, 0, TOP,
		{ { at = 0, w = 6, y = FLOOR, h = 9 }, { at = -14.5, w = 8, y = 5, h = 6 }, { at = 14.5, w = 8, y = 5, h = 6 } },
		{ outside(NZ), inside(PZ) }, { PZ })
	-- back wall: the accent wall behind the desk
	self:wall(shell, "Back", "x", -21, 21, 18, 19, 0, TOP,
		{ { at = -14.5, w = 8, y = 5, h = 6 }, { at = 14.5, w = 8, y = 5, h = 6 } },
		{ outside(PZ), inside(NZ, COL.accent) }, { NZ })
	self:window(shell, -14.5, 5, -18.5, NZ, "FrontWindowL", true)
	self:window(shell, 14.5, 5, -18.5, NZ, "FrontWindowR", true)
	self:window(shell, -14.5, 5, 18.5, PZ, "BackWindowL")
	self:window(shell, 14.5, 5, 18.5, PZ, "BackWindowR")
	self:module(shell, "FrontDoor", facing(V(0, FLOOR, -18.5), NZ), "FrontDoor")
	self:module(shell, "Lantern", facing(V(-4.7, 7.6, -19), NZ), "LanternL")
	self:module(shell, "Lantern", facing(V(4.7, 7.6, -19), NZ), "LanternR")

	-- the stone base course outside, front and back, and its ledge
	for _, s in ipairs({ { "BaseFront", -19.4, -19, NZ, { { at = 0, w = 7.4, y = 0, h = 3 } } }, { "BaseBack", 19, 19.4, PZ, {} } }) do
		self:wall(shell, s[1], "x", -21.4, 21.4, s[2], s[3], 0, 3, s[5], { { dir = s[4], tex = TEX.stone } })
		local z = s[4].Z
		for _, span in ipairs(#s[5] > 0 and { { -21.5, -3.7 }, { 3.7, 21.5 } } or { { -21.5, 21.5 } }) do
			self:box(shell, s[1] .. "_Ledge", span[1], span[2], 3, 3.3, math.min(19 * z, 19.55 * z), math.max(19 * z, 19.55 * z), COL.trim)
		end
	end
	-- corner boards
	for _, c in ipairs({ { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 } }) do
		local x, z = c[1], c[2]
		self:box(shell, "CornerBoard", math.min(20.2 * x, 21.15 * x), math.max(20.2 * x, 21.15 * x), 3.3, TOP,
			math.min(18.2 * z, 19.15 * z), math.max(18.2 * z, 19.15 * z), COL.trim)
	end

	-- ceiling and roof
	self:box(roof, "Ceiling", -20, 20, TOP, TOP + 0.3, -18, 18, COL.ceiling)
	local ridge = TOP + 19 * SLOPE
	self:slope(roof, "RoofFront", V(-21, ridge, 0), V(21, ridge, 0), NZ, 19, SLOPE, { overA = 1.5, overB = 1.5 })
	self:slope(roof, "RoofBack", V(-21, ridge, 0), V(21, ridge, 0), PZ, 19, SLOPE, { overA = 1.5, overB = 1.5 })
	self:box(roof, "Ridge", -22.7, 22.7, ridge + 0.4, ridge + 0.85, -0.55, 0.55, COL.ridge)
	self:module(roof, "Chimney", facing(V(12, 19, 7), NZ), "Chimney")
	for _, x in ipairs({ -10, 10 }) do
		for _, z in ipairs({ -8, 8 }) do self:lamp(roof, "CeilingLamp", x, TOP - 0.1, z) end
	end

	-- the porch: a gabled bay over the entrance
	local porch = folder(g, "Porch")
	local base = self:box(porch, "PorchBase", -8, 8, 0, 0.8, -25, -19.4, COL.stone)
	for _, d in ipairs({ NZ, NX, PX }) do self:skin(base, d, TEX.stone) end
	local deck = self:box(porch, "PorchDeck", -8.2, 8.2, 0.8, FLOOR, -25.2, -19, COL.timber)
	self:skin(deck, V(0, 1, 0), TEX.deck)
	self:module(porch, "PorchSteps", facing(V(0, FLOOR, -25.2), NZ), "PorchSteps")
	self:module(porch, "PorchPost", facing(V(-7, FLOOR, -24.2), NZ), "PorchPostL")
	self:module(porch, "PorchPost", facing(V(7, FLOOR, -24.2), NZ), "PorchPostR")
	self:module(porch, "GableTruss", facing(V(0, 11, -24.6), NZ), "GableTruss")
	for _, x in ipairs({ -7, 7 }) do
		self:box(porch, "PorchBeam", x - 0.4, x + 0.4, 10.3, 11, -23.9, -19, COL.timber)
	end
	self:box(porch, "PorchCeiling", -8, 8, 11, 11.15, -24, -19, COL.trim)
	local PS = 0.75
	for _, d in ipairs({ NX, PX }) do
		self:slope(porch, "PorchRoof", V(0, 17, -25.4), V(0, 17, -19), d, 8, PS, { thick = 0.5, over = 1.0 })
		-- behind the wall line only the top of the bay's roof goes on, to meet the main roof (it hides in the attic)
		self:slope(porch, "PorchRoofBack", V(0, 17, -19), V(0, 17, -14.8), d, 2.6, PS, { thick = 0.5, over = 0 })
	end
	self:box(porch, "PorchRidge", -0.5, 0.5, 17.45, 17.85, -25.6, -15.4, COL.ridge)
	self:module(porch, "Doormat", facing(V(0, FLOOR, -21.2), NZ), "Doormat")
	-- the way in: a stone path from the steps to the front of the plot, and the mailbox beside it
	local site = folder(g, "Site")
	local path = self:box(site, "Path", -3, 3, 0, 0.12, -47, -28.25, COL.stone)
	self:skin(path, Vector3.new(0, 1, 0), TEX.stone, rgb(214, 208, 200))
	self:module(site, "Mailbox", facing(V(5.4, 0, -45), NZ), "Mailbox")
	self:lamp(porch, "PorchLamp", 0, 10.95, -21.5, 18, 0.2)

	-- places
	self:place(g, "Desk", CFrame.new(0, FLOOR, 15.4), "desk: its player side faces the room (-Z)")
	self:place(g, "Chair", CFrame.new(0, FLOOR, 12.65), "chair: the sitter faces the desk (+Z)")
	self:place(g, "CameraStand", facing(V(-9, FLOOR, 8), (V(0, 0, 12.6) - V(-9, 0, 8)).Unit) * CFrame.Angles(0, -math.pi / 2, 0),
		"camera stand: the camera looks at the chair")
	self:place(g, "Spawn", facing(V(0, FLOOR, -12), PZ), "where a player arrives, facing the desk")
	-- furnishings, by the module's name in the furnishing sets (see creator_house_furnish.lua): Room_<Module>[_n]
	local PX, NX = V(1, 0, 0), V(-1, 0, 0)
	local function onFront(x, h) return facing(V(x, FLOOR + h, -18), PZ) end      -- on the front wall's inside face
	local function onBack(x, h) return facing(V(x, FLOOR + h, 18), NZ) end        -- on the back (teal) wall
	self:place(g, "Room_Rug", facing(V(0, FLOOR, 10.5), NZ), "under the desk and chair")
	self:place(g, "Room_Bed", facing(V(-20, FLOOR, -15.5), PX), "headboard to the side wall, in the front corner")
	self:place(g, "Room_Bedside", facing(V(-20, FLOOR, -11.8), PX))
	self:place(g, "Room_Bookcase", onFront(7.5, 0))
	self:place(g, "Room_BeanBag", facing(V(14, FLOOR, -12.5), (V(0, 0, 2) - V(14, 0, -12.5)).Unit))
	self:place(g, "Room_FloorLamp", facing(V(17.8, FLOOR, -16), PZ))
	self:place(g, "Room_Plant", facing(V(17.6, FLOOR, 15.6), NZ))
	self:place(g, "Room_Games", facing(V(10.5, FLOOR, -10), NZ))
	self:place(g, "Room_Foam", onBack(0, 7), "above the desk's screen")
	self:place(g, "Room_Bunting", onBack(0, 11.2))
	self:place(g, "Room_Posters", onBack(-6.3, 5.5))
	self:place(g, "Room_Shelf", onBack(6.3, 6))
	self:place(g, "Room_Board", onFront(-7.3, 4))
	self:place(g, "Room_Hook", onFront(-4.1, 4.5))
	self:place(g, "Room_Clock", facing(V(20, FLOOR + 11.3, 0), NX), "above the kitchen side's doorway")
	for i, x in ipairs({ -14.5, 14.5 }) do self:place(g, "Room_Curtains_F" .. i, onFront(x, 4)) end
	self:place(g, "Room_Awards", onBack(6.3, 9.2), "creator awards, above the shelf")
	-- (no curtains on the back wall: the shelf and the posters hang between the desk and its windows)
	return g
end

-- ---------------------------------------------------------------- the recording room's side walls (two versions each)

-- side = +1 (the viewer's left from the front: the kitchen side) or -1 (the vlogging side)
function Builder:sideWall(house, side)
	local name = (side > 0 and "SideLeft" or "SideRight") .. "_Wall"
	local g = folder(house, name)
	local out = V(side, 0, 0)
	local x0, x1 = math.min(20 * side, 21 * side), math.max(20 * side, 21 * side)
	self:wall(g, "Wall", "z", -18, 18, x0, x1, 0, 15,
		{ { at = -9, w = 8, y = 5, h = 6 }, { at = 9, w = 8, y = 5, h = 6 } },
		{ { dir = out, tex = TEX.siding }, { dir = -out, tex = TEX.plaster, tint = COL.recording } }, { -out })
	self:gable(g, "Gable", x0, x1, 19, 15, 19 * SLOPE, side)
	self:window(g, 20.5 * side, 5, -9, out, "WindowA")
	self:window(g, 20.5 * side, 5, 9, out, "WindowB")
	for i, z in ipairs({ -9, 9 }) do self:place(g, "Room_Curtains_S" .. i, facing(V(20 * side, FLOOR + 4, z), -out)) end
	local bx0, bx1 = math.min(21 * side, 21.4 * side), math.max(21 * side, 21.4 * side)
	self:wall(g, "Base", "z", -19, 19, bx0, bx1, 0, 3, {}, { { dir = out, tex = TEX.stone } })      -- the front and back bases own the corners
	self:box(g, "Base_Ledge", math.min(21 * side, 21.55 * side), math.max(21 * side, 21.55 * side), 3, 3.3, -19, 19, COL.trim)
	return g
end

function Builder:sideDoorway(house, side)
	local name = (side > 0 and "SideLeft" or "SideRight") .. "_Doorway"
	local g = folder(house, name)
	local out = V(side, 0, 0)
	local wing = side > 0 and COL.kitchen or COL.vlog
	local x0, x1 = math.min(20 * side, 21 * side), math.max(20 * side, 21 * side)
	-- up to the wing's ceiling the far face is the wing's own wall; above it, outside wall again
	self:wall(g, "Wall", "z", -18, 18, x0, x1, 0, 13, { { at = 0, w = 8, y = FLOOR, h = 10 } },
		{ { dir = out, tex = TEX.plaster, tint = wing }, { dir = -out, tex = TEX.plaster, tint = COL.recording } }, { out, -out })
	self:wall(g, "WallTop", "z", -18, 18, x0, x1, 13, 15, {},
		{ { dir = out, tex = TEX.siding }, { dir = -out, tex = TEX.plaster, tint = COL.recording } })
	self:gable(g, "Gable", x0, x1, 19, 15, 19 * SLOPE, side)
	local sill = self:box(g, "Threshold", x0 + 0.02, x1 - 0.02, 0.9, FLOOR + 0.02, -3.98, 3.98, COL.stone)
	self:skin(sill, V(0, 1, 0), TEX.oak)
	self:module(g, "Doorway", facing(V(20.5 * side, FLOOR, 0), out), "Doorway")
	return g
end

-- ---------------------------------------------------------------- a wing (kitchen at +X, vlogging room at -X)

function Builder:wing(house, side)
	local kitchen = side > 0
	local g = folder(house, kitchen and "Kitchen" or "Vlog")
	local shell, roof = folder(g, "Shell"), folder(g, "Roof")
	local TOP = 13
	local out = V(side, 0, 0)
	local tint = kitchen and COL.kitchen or COL.vlog
	local function X(a) return a * side end                                  -- distance from the house's middle, on this side
	local function span(a, b) return math.min(X(a), X(b)), math.max(X(a), X(b)) end

	local fx0, fx1 = span(21, 61)
	local floor = self:box(shell, "Floor", fx0, fx1, 0, FLOOR, -17, 17, COL.stone)
	self:skin(floor, V(0, 1, 0), kitchen and TEX.tiles or TEX.birch)

	local wx0, wx1 = span(21, 62)
	local frontWindows = { { at = X(31), w = 8, y = 5, h = 6 }, { at = X(51), w = 8, y = 5, h = 6 } }
	self:wall(shell, "Front", "x", wx0, wx1, -18, -17, 0, TOP, frontWindows,
		{ { dir = NZ, tex = TEX.siding }, { dir = PZ, tex = TEX.plaster, tint = tint } }, { PZ })
	self:window(shell, X(31), 5, -17.5, NZ, "FrontWindowA", true)
	self:window(shell, X(51), 5, -17.5, NZ, "FrontWindowB", true)
	for i, d in ipairs({ 31, 51 }) do self:place(g, "Room_Curtains_F" .. i, facing(V(X(d), FLOOR + 4, -17), PZ)) end

	-- back wall: the kitchen has one window, over the sink; the vlogging room keeps the wall whole for its backdrop
	local backWindows = kitchen and { { at = X(52.4), w = 8, y = 5, h = 6 } } or {}
	self:wall(shell, "Back", "x", wx0, wx1, 17, 18, 0, TOP, backWindows,
		{ { dir = PZ, tex = TEX.siding }, { dir = NZ, tex = TEX.plaster, tint = tint } }, { NZ })
	if kitchen then self:window(shell, X(52.4), 5, 17.5, PZ, "SinkWindow") end

	-- the end wall
	local ex0, ex1 = span(61, 62)
	local endWindows = kitchen and { { at = -7, w = 8, y = 5, h = 6 } } or { { at = -8, w = 8, y = 5, h = 6 }, { at = 8, w = 8, y = 5, h = 6 } }
	self:wall(shell, "End", "z", -17, 17, ex0, ex1, 0, TOP, endWindows,
		{ { dir = out, tex = TEX.siding }, { dir = -out, tex = TEX.plaster, tint = tint } }, { -out })
	for i, o in ipairs(endWindows) do self:window(shell, X(61.5), 5, o.at, out, "EndWindow" .. i) end
	self:gable(shell, "Gable", ex0, ex1, 18, TOP, 18 * SLOPE, side)

	-- stone base and ledge round the three outside walls
	local bx0, bx1 = span(21.4, 62.4)
	for _, s in ipairs({ { "BaseFront", -18.4, -18, NZ }, { "BaseBack", 18, 18.4, PZ } }) do
		self:wall(shell, s[1], "x", bx0, bx1, s[2], s[3], 0, 3, {}, { { dir = s[4], tex = TEX.stone } })
		local z = s[4].Z
		local lx0, lx1 = span(21.4, 62.55)
		self:box(shell, s[1] .. "_Ledge", lx0, lx1, 3, 3.3, math.min(18 * z, 18.55 * z), math.max(18 * z, 18.55 * z), COL.trim)
	end
	local e0, e1 = span(62, 62.4)
	self:wall(shell, "BaseEnd", "z", -18, 18, e0, e1, 0, 3, {}, { { dir = out, tex = TEX.stone } })
	local l0, l1 = span(62, 62.55)
	self:box(shell, "BaseEnd_Ledge", l0, l1, 3, 3.3, -18, 18, COL.trim)
	for _, z in ipairs({ -1, 1 }) do
		local c0, c1 = span(61.2, 62.15)
		self:box(shell, "CornerBoard", c0, c1, 3.3, TOP, math.min(17.2 * z, 18.15 * z), math.max(17.2 * z, 18.15 * z), COL.trim)
	end

	-- ceiling and roof: the ridge runs from the end gable to the recording room's wall
	self:box(roof, "Ceiling", fx0, fx1, TOP, TOP + 0.3, -17, 17, COL.ceiling)
	local ridge = TOP + 18 * SLOPE
	local a, b = V(X(21), ridge, 0), V(X(62), ridge, 0)
	self:slope(roof, "RoofFront", a, b, NZ, 18, SLOPE, { overB = 1.5 })
	self:slope(roof, "RoofBack", a, b, PZ, 18, SLOPE, { overB = 1.5 })
	local r0, r1 = span(21, 63.7)
	self:box(roof, "Ridge", r0, r1, ridge + 0.4, ridge + 0.85, -0.55, 0.55, COL.ridge)
	for _, x in ipairs({ 31, 51 }) do
		for _, z in ipairs({ -8, 8 }) do self:lamp(roof, "CeilingLamp", X(x), TOP - 0.1, z) end
	end

	if kitchen then
		-- the kitchen's slots: backs to the back wall (inside face Z 17), fronts to the room. The L starts in the
		-- far back corner and runs along the back wall towards the recording room.
		local back = function(d) return facing(V(X(d), FLOOR, 17), NZ) end
		self:place(g, "Counter_Corner", back(61), "the wall corner itself")
		self:place(g, "Counter_Straight", back(56.4))
		self:place(g, "Counter_Sink", back(52.4), "under the window")
		self:place(g, "Counter_Prep", back(48.4))
		self:place(g, "Oven", back(44.4), "oven slot, 4.0 wide")
		self:place(g, "Counter_Drawers", back(40.4))
		self:place(g, "Counter_End", back(37.75))
		self:place(g, "Fridge", back(32), "fridge slot, 4.0 wide; its doors need 3.5 clear in front")
		-- the short leg of the L, along the end wall (inside face at 61), fronts to the room
		local leg = function(z) return facing(V(X(61), FLOOR, z), -out) end
		self:place(g, "Counter_Straight2", leg(12.4))
		self:place(g, "Counter_Drawers2", leg(8.4))
		self:place(g, "Counter_End2", leg(5.75))
		self:place(g, "Island", facing(V(X(44), FLOOR, 1), NZ), "island, 8.0 x 3.6, long side along X")
		self:place(g, "Room_KitchenRug", facing(V(X(46), FLOOR, -10.5), NZ), "round rug under the dining table")
		self:place(g, "Room_DiningTable", facing(V(X(46), FLOOR + 0.12, -10.5), NZ), "dining table, 7 x 4, long side along X")
		for i, d in ipairs({ 44.2, 47.8 }) do
			self:place(g, "Room_DiningChair_" .. i, facing(V(X(d), FLOOR + 0.12, -7.6), NZ))
			self:place(g, "Room_DiningChair_" .. (i + 2), facing(V(X(d), FLOOR + 0.12, -13.4), PZ))
		end
		self:place(g, "CameraStand", facing(V(X(31), FLOOR, -9), (V(X(44), 0, 1) - V(X(31), 0, -9)).Unit) * CFrame.Angles(0, -math.pi / 2, 0),
			"camera stand: the camera looks at the island")
	else
		-- the set: backdrop on the back wall, sofa on its paper, low table before it; camera and lights face it
		local function onBack(d, h) return facing(V(X(d), FLOOR + h, 17), NZ) end
		local function onEnd(z, h) return facing(V(X(61), FLOOR + h, z), -out) end
		local function at(d, z, to) return facing(V(X(d), FLOOR, z), (to - V(X(d), 0, z)).Unit) end
		local subject = V(X(41), 0, 12)
		self:place(g, "Room_Backdrop", onBack(41, 0), "backdrop against the back wall; its paper runs 8.7 forward")
		self:place(g, "Room_Sofa", facing(V(X(41), FLOOR, 14.2), NZ), "on the paper")
		self:place(g, "Room_Table", facing(V(X(41), FLOOR, 6.6), NZ), "low table before the sofa")
		self:place(g, "Room_Microphone", facing(V(X(42.2), FLOOR + 1.5, 6.6), NZ), "on the table")
		self:place(g, "CameraStand", facing(V(X(41), FLOOR, -3), PZ) * CFrame.Angles(0, -math.pi / 2, 0), "camera stand: the camera looks at the backdrop")
		self:place(g, "Room_RingLight", at(36.2, -0.5, subject))
		self:place(g, "Room_Softbox", at(47.5, 1.5, subject))
		self:place(g, "Room_Display", at(52.5, 9.5, V(X(41), 0, -3)), "product stand beside the set, turned to the camera")
		self:place(g, "Room_Parcels", at(55.5, -12, V(X(41), 0, 0)), "the post, in the front corner")
		self:place(g, "Room_LedSign", onBack(53.5, 6.4))
		self:place(g, "Room_Panels", onBack(28.2, 5))
		self:place(g, "Room_HangingPlant", onBack(58.6, 4.6))
		self:place(g, "Room_VlogShelf", onEnd(0, 5.2), "between the end wall's windows")
		self:place(g, "Room_WallArt", facing(V(X(41), FLOOR + 5, -17), PZ), "between the front windows")
		self:place(g, "Room_Headphones", facing(V(X(58), FLOOR + 3.6, -17), PZ), "front wall, by the corner")
		self:place(g, "Room_VlogRug", facing(V(X(37), FLOOR, -11), NZ), "second seating group, in the front half")
		self:place(g, "Room_Armchair_1", facing(V(X(31.6), FLOOR + 0.12, -11), out))
		self:place(g, "Room_Armchair_2", facing(V(X(42.4), FLOOR + 0.12, -11), -out))
		self:place(g, "Room_SideTable", facing(V(X(37), FLOOR + 0.12, -14.6), PZ))
		self:place(g, "Room_Pouf", facing(V(X(37), FLOOR + 0.12, -9.2), NZ))
		self:place(g, "Room_VlogLamp", facing(V(X(27.6), FLOOR, -15.2), PZ))
		self:place(g, "Room_Cabinet", facing(V(X(22), FLOOR, -10), out), "storage, its back to the wall shared with the recording room")
	end
	return g
end

-- ---------------------------------------------------------------- building and staging

local function parkFolder(house)
	local ss = game:GetService("ServerStorage")
	local root = ss:FindFirstChild("CreatorHouseParked")
	if not root then
		root = Instance.new("Folder")
		root.Name = "CreatorHouseParked"
		root.Parent = ss
	end
	local id = house:GetAttribute("ParkId")
	if not id then
		id = game:GetService("HttpService"):GenerateGUID(false)
		house:SetAttribute("ParkId", id)
	end
	local f = root:FindFirstChild(id)
	if not f then
		f = Instance.new("Folder")
		f.Name = id
		f.Parent = root
	end
	return f
end

-- Show the groups of `stage` (1, 2 or 3) and park the others. Nothing is rebuilt and nothing moves.
function House.setStage(house, stage)
	local want = {}
	for _, n in ipairs(House.STAGES[stage]) do want[n] = true end
	local park = parkFolder(house)
	for _, n in ipairs(House.GROUPS) do
		local here, away = house:FindFirstChild(n), park:FindFirstChild(n)
		if want[n] and not here and away then
			away.Parent = house
		elseif not want[n] and here then
			here.Parent = park
		end
		task.wait()
	end
	house:SetAttribute("Stage", stage)
	return house
end

-- opts: parent, origin (CFrame, default identity), stage (default 1), kit (a Folder or Model holding the
-- kit's modules by name), name. Returns the house Model and the list of kit modules it could not find.
function House.build(opts)
	local self = setmetatable({ origin = opts.origin or CFrame.new(), kit = opts.kit, missing = {} }, Builder)
	local house = Instance.new("Model")
	house.Name = opts.name or "CreatorHouse"
	house.WorldPivot = self.origin
	house.Parent = opts.parent or workspace
	self:core(house); task.wait()
	for _, side in ipairs({ -1, 1 }) do
		self:sideWall(house, side); task.wait()
		self:sideDoorway(house, side); task.wait()
		self:wing(house, side); task.wait()
	end
	House.setStage(house, opts.stage or 1)
	local missing = {}
	for n in pairs(self.missing) do table.insert(missing, n) end
	table.sort(missing)
	return house, missing
end

return House
