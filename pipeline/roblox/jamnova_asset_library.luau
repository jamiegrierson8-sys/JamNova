--[[
Builds Workspace.JamNovaAssetLibrary in the private test place (C85, 2026-12-09).
Run with execute_luau (datamodel_type "Edit"). It CLONES the installed assets; nothing it reads
is changed. It destroys and rebuilds only Workspace.JamNovaAssetLibrary.
Sources it reads (as they stood on 2026-12-09; since C85 they live under
ServerStorage.JamNovaArchive["ProductionInstalls (originals the library was cloned from)"]):
workspace.PCTiersV3, CameraTiersV10 and the family folders of workspace.CreatorHouse (DesksSplit among them),
plus ServerStorage.CreatorHouseTools.HouseKit for the doormat and mailbox. To rebuild, move
those folders back where it expects them, or change the paths below.
Layout: rows run along -X (tier 1 on the viewer's left), rows step back along +Z from Z = 600;
fronts face -Z; every model is placed with identity rotation and its pivot on the floor (Y = 0).
]]
local CH = workspace.CreatorHouse
local LIB_Z0, GAP, ROW_GAP, CAT_GAP = 600, 3, 9, 18
local MATTE = game:GetService("MaterialService"):FindFirstChild("CreatorHouseMatte")
local old = workspace:FindFirstChild("JamNovaAssetLibrary") if old then old:Destroy() end
local lib = Instance.new("Folder") lib.Name = "JamNovaAssetLibrary"
local signs = Instance.new("Folder") signs.Name = "_Signs (locked)" signs.Parent = lib
lib.Parent = workspace

local function pad(n) return string.format("%02d", n) end
local function attr(m, t) for k, v in pairs(t) do if v ~= nil then m:SetAttribute(k, v) end end end

local function sign(text, sub, pos, w, d, big)
  -- a plate tilted 60 degrees back, its Front face towards a viewer standing at -Z
  local p = Instance.new("Part")
  p.Name = "Sign_" .. text:gsub("[^%w]+", "_")
  p.Anchored, p.Locked, p.CanCollide, p.CastShadow = true, true, false, false
  p.Size = Vector3.new(w, d, 0.1)
  p.CFrame = CFrame.new(pos.X, 0.12 + 0.25 * d, pos.Z) * CFrame.Angles(math.rad(60), 0, 0)
  p.Color = big and Color3.fromRGB(46, 52, 74) or Color3.fromRGB(68, 74, 96)
  p.Material = Enum.Material.SmoothPlastic
  local g = Instance.new("SurfaceGui") g.Face = Enum.NormalId.Front g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud g.PixelsPerStud = 40 g.LightInfluence = 0 g.Parent = p
  local t = Instance.new("TextLabel") t.BackgroundTransparency = 1 t.Size = UDim2.fromScale(1, 1) t.TextScaled = true
  t.Font = Enum.Font.GothamBold t.TextColor3 = Color3.new(1, 1, 1)
  t.Text = sub and (text .. "\n" .. sub) or text
  t.Parent = g
  p.Parent = signs
  return p
end

-- row: {cat, path = {"01 Equipment","PCs"}, title, items = {{src, name, title, attrs}}}
local zc = LIB_Z0
local lastCat = nil
local extentX = 0
local function folderAt(path)
  local f = lib
  for _, n in ipairs(path) do
    local c = f:FindFirstChild(n)
    if not c then c = Instance.new("Folder") c.Name = n c.Parent = f end
    f = c
  end
  return f
end

local function buildRow(row)
  if row.path[1] ~= lastCat then
    if lastCat then zc += CAT_GAP end
    sign(row.path[1], nil, Vector3.new(18, 0, zc - 4), 30, 5, true)
    lastCat = row.path[1]
  end
  local dest = folderAt(row.path)
  local holder = Instance.new("Folder")
  local x, depth = 0, 0
  for _, it in ipairs(row.items) do
    local m = it.src:Clone()
    m.Name = it.name
    for _, d in ipairs(m:GetDescendants()) do if d:IsA("BasePart") then d.Anchored = true end end
    attr(m, it.attrs or {})
    m:SetAttribute("LibraryTitle", it.title)
    m:PivotTo(CFrame.new())
    local cf, s = m:GetBoundingBox()
    local maxX, minZ = cf.Position.X + s.X / 2, cf.Position.Z - s.Z / 2
    local px, pz = -x - maxX, (zc + 2.2) - minZ
    m:PivotTo(CFrame.new(px, 0, pz))
    m.Parent = holder
    local lw = math.max(s.X, 2.2)
    sign(it.title, it.name, Vector3.new(-x - lw / 2, 0, zc + 0.9), lw, 1.3, false)
    x += lw + GAP
    depth = math.max(depth, s.Z)
  end
  sign(row.title, nil, Vector3.new(14, 0, zc + 2.2 + depth / 2), 22, math.max(2, math.min(depth, 4)), false)
  extentX = math.max(extentX, x)
  for _, m in ipairs(holder:GetChildren()) do m.Parent = dest end
  holder:Destroy()
  zc += 2.2 + depth + ROW_GAP
  task.wait()
end

local function tierOf(name) return tonumber(name:match("(%d%d)")) end
local function tiered(folder, pattern, nameFn, titleFn, cat)
  local items = {}
  for t = 1, 10 do
    local src = folder:FindFirstChild(pattern:format(t))
    if src then
      table.insert(items, { src = src, name = nameFn(t), title = titleFn(t, src), attrs = { Tier = t, Category = cat, Slug = nameFn(t) } })
    end
  end
  return items
end
local function chTitle(t, src) return "Tier " .. t .. ": " .. (src:GetAttribute("Name") or src.Name) end

local rows = {}
table.insert(rows, { path = {"01 Equipment", "PCs"}, title = "PCs (painted, tiers 1-10)",
  items = tiered(workspace.PCTiersV3, "PC%02dv3", function(t) return "pc-tier-" .. pad(t) .. "-v3" end, function(t) return "PC tier " .. t end, "pc") })
-- The desks are the split versions (C85, 2026-12-10): the approved painted desks with the furniture
-- (Model "Desk") and every desk-top item a separate Model. Installed by creator_house_install.lua into
-- CreatorHouse.Desks, then settled (Main renamed Desk; the desk's own glow and DeskFixtures moved into
-- it); kept as CreatorHouse_Showcases.DesksSplit in the archive. The combined desks are
-- workspace.DeskTiersV3 (ProductionInstalls) and their former library copies are in
-- ServerStorage.JamNovaArchive["CombinedDesks_C85 (library copies replaced by the split desks)"].
table.insert(rows, { path = {"01 Equipment", "Desks"}, title = "Desks (painted, tiers 1-10): each item a separate Model",
  items = tiered(CH.DesksSplit, "desk-tier-%02d-v3-split", function(t) return "desk-tier-" .. pad(t) .. "-v3-split" end, function(t) return "Desk tier " .. t end, "desk") })
table.insert(rows, { path = {"01 Equipment", "Chairs"}, title = "Chairs (tiers 1-10)",
  items = tiered(CH.Chairs, "chair-tier-%02d-v1", function(t) return "chair-tier-" .. pad(t) .. "-v1" end, chTitle, "chair") })
table.insert(rows, { path = {"01 Equipment", "Cameras"}, title = "Cameras (painted, tiers 1-10)",
  items = tiered(workspace.CameraTiersV10, "CameraTier%02d", function(t) return "camera-tier-" .. pad(t) .. "-v10" end, function(t) return "Camera tier " .. t end, "camera") })
table.insert(rows, { path = {"01 Equipment", "Camera Stands"}, title = "Camera stands (tiers 1-10)",
  items = tiered(CH.Stands, "camera-stand-%02d-v1", function(t) return "camera-stand-" .. pad(t) .. "-v1" end, chTitle, "camera stand") })
table.insert(rows, { path = {"02 Kitchen Appliances", "Ovens"}, title = "Ovens (tiers 1-10; door opens)",
  items = tiered(CH.Ovens, "oven-tier-%02d-v1", function(t) return "oven-tier-" .. pad(t) .. "-v1" end, chTitle, "oven") })
table.insert(rows, { path = {"02 Kitchen Appliances", "Fridges"}, title = "Fridges (tiers 1-10; doors open)",
  items = tiered(CH.Fridges, "fridge-tier-%02d-v1", function(t) return "fridge-tier-" .. pad(t) .. "-v1" end, chTitle, "fridge") })
local ORDER = {"Straight", "Drawers", "Sink", "Prep", "Corner", "End", "Main"}
for t = 1, 10 do
  local set = CH.Counters["counter-tier-" .. pad(t) .. "-v1"]
  local items = {}
  for _, mod in ipairs(ORDER) do
    local sub = set:FindFirstChild(mod)
    if sub then
      local modName = mod == "Main" and "WallAccessory" or mod
      local nm = set.Name .. "_" .. modName
      table.insert(items, { src = sub, name = nm, title = (mod == "Main" and "Wall accessory" or (mod .. " unit")),
        attrs = { Tier = t, Category = "counter module", Slug = set.Name, Module = modName, Family = "counters", SetName = set:GetAttribute("Name") } })
    end
  end
  table.insert(rows, { path = {"03 Kitchen Units", "Counters", "Tier " .. pad(t)}, title = "Counters tier " .. t .. ": " .. (set:GetAttribute("Name") or ""), items = items })
end
table.insert(rows, { path = {"03 Kitchen Units", "Islands and Tables"}, title = "Islands and kitchen tables (tiers 1-10)",
  items = tiered(CH.Counters, "island-tier-%02d-v1", function(t) return "island-tier-" .. pad(t) .. "-v1" end, chTitle, "island") })

local FOODS = {"apple","banana","carrot","cucumber","orange","pear","potato","strawberry","tomato","watermelon"}
local whole, cut = {}, {}
for _, f in ipairs(FOODS) do
  local slug = "food-" .. f .. "-v1"
  local w, c = CH.Foods:FindFirstChild(slug), CH.FoodsShow:FindFirstChild(slug .. "-cut")
  local nm = (w and w:GetAttribute("Name")) or f
  if w then table.insert(whole, { src = w, name = slug, title = nm, attrs = { Note = "Whole: the cut pieces P1-P5 are inside, hidden (Transparency 1). To cut it, show the pieces and hide the main mesh." } }) end
  if c then table.insert(cut, { src = c, name = slug .. "_Cut", title = nm .. " (cut)", attrs = { Note = "Cut: the same model with the pieces shown and the whole mesh hidden." } }) end
end
table.insert(rows, { path = {"04 Food", "Whole"}, title = "Food, whole (choppable)", items = whole })
table.insert(rows, { path = {"04 Food", "Cut"}, title = "Food, cut into pieces", items = cut })

local function setRow(path, title, set, cat, rename, extras)
  local items = {}
  local subs = set:GetChildren()
  table.sort(subs, function(a, b) return a:GetPivot().Position.X > b:GetPivot().Position.X end) -- asset +x is Roblox -X
  for _, sub in ipairs(subs) do
    if sub:IsA("Model") then
      local mod = (rename and rename[sub.Name]) or sub.Name
      table.insert(items, { src = sub, name = set.Name .. "_" .. mod, title = mod:gsub("(%l)(%u)", "%1 %2"),
        attrs = { Category = cat, Slug = set.Name, Module = mod, SetName = set:GetAttribute("Name") } })
    end
  end
  for _, e in ipairs(extras or {}) do
    table.insert(items, { src = e[1], name = set.Name .. "_" .. e[2], title = e[2], attrs = { Category = cat, Slug = set.Name, Module = e[2], SetName = set:GetAttribute("Name") } })
  end
  table.insert(rows, { path = path, title = title, items = items })
end
local KIT = game.ServerStorage.CreatorHouseTools.HouseKit
setRow({"05 Baking", "Ingredients"}, "Baking ingredients and mixtures", CH.Baking["baking-ingredients-v1"], "baking ingredient")
setRow({"05 Baking", "Products"}, "Baking: unbaked and baked goods", CH.Baking["baking-goods-v1"], "baking product")

local CAKES = {"book","burger","camera","controller","duck","mug","phone","pot","sneaker","soap"}
local cw, cc = {}, {}
for _, f in ipairs(CAKES) do
  local slug = "cake-" .. f .. "-v1"
  local w, c = CH.Cakes:FindFirstChild(slug), CH.CakesShow:FindFirstChild(slug .. "-cut")
  local nm = f:sub(1,1):upper() .. f:sub(2)
  if w then table.insert(cw, { src = w, name = slug, title = nm, attrs = { Note = "Whole: the two cut halves P1-P2 are inside, hidden (Transparency 1). To cut it, show them and hide the main mesh." } }) end
  if c then table.insert(cc, { src = c, name = slug .. "_Cut", title = nm .. " (cut)", attrs = { Note = "Cut: the halves shown, the whole mesh hidden." } }) end
end
table.insert(rows, { path = {"06 Real or Cake", "Whole"}, title = "Real or Cake, whole", items = cw })
table.insert(rows, { path = {"06 Real or Cake", "Cut"}, title = "Real or Cake, cut open", items = cc })

setRow({"07 Kitchenware", "Tools and Cookware"}, "Kitchen tools and cookware", CH.Kitchenware["kitchenware-tools-v1"], "kitchenware")
setRow({"07 Kitchenware", "Tableware and Small Appliances"}, "Tableware, storage and small appliances", CH.Kitchenware["kitchenware-table-v1"], "kitchenware")

setRow({"08 Furniture and Decorations", "Recording Room - Floor"}, "Recording room: floor furniture", CH.Furnishings["room-recording-floor-v1"], "furniture")
setRow({"08 Furniture and Decorations", "Recording Room - Wall"}, "Recording room: wall decorations (shown at hanging height)", CH.Furnishings["room-recording-wall-v1"], "wall decoration")
setRow({"08 Furniture and Decorations", "Vlog Room - Floor"}, "Vlog room: floor furniture and lights", CH.Furnishings["room-vlog-floor-v1"], "furniture")
setRow({"08 Furniture and Decorations", "Vlog Room - Wall"}, "Vlog room: wall decorations (shown at hanging height)", CH.Furnishings["room-vlog-wall-v1"], "wall decoration")
setRow({"08 Furniture and Decorations", "Living and Dining Extras"}, "Living, dining and kitchen extras", CH.Furnishings["room-extras-v1"], "furniture")

setRow({"09 Architecture", "Doors and Windows"}, "House openings: doors, windows, lantern, doormat", CH.House["house-openings-v1"], "architecture", nil, { { KIT.Doormat, "Doormat" } })
setRow({"09 Architecture", "Porch and Roof"}, "Porch, chimney, gable truss, mailbox", CH.House["house-porch-v1"], "architecture", nil, { { KIT.Mailbox, "Mailbox" } })

for i, row in ipairs(rows) do buildRow(row) end

-- floor under everything
local floor = Instance.new("Part")
floor.Name = "LibraryFloor" floor.Anchored = true floor.Locked = true
local W, D = extentX + 40, (zc - LIB_Z0) + 20
floor.Size = Vector3.new(W, 1, D)
floor.CFrame = CFrame.new(-extentX / 2 + 10, -0.5, LIB_Z0 + D / 2 - 10)
floor.Color = Color3.fromRGB(196, 200, 206)
floor.Material = Enum.Material.SmoothPlastic
if MATTE then floor.MaterialVariant = MATTE.Name end
floor.Parent = signs
local n = 0 for _, d in ipairs(lib:GetDescendants()) do if d:IsA("Model") and d.Parent:IsA("Folder") then n += 1 end end
return string.format("rows %d, models %d, extentX %.0f, z %d..%.0f", #rows, n, extentX, LIB_Z0, zc)
