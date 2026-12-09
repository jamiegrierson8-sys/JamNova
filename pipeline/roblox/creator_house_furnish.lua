-- Stands one tier's equipment on a house's placement points (see creator_house_build.lua).
-- Kept in the test place as ServerStorage.CreatorHouseTools.Furnish:
--   require(game.ServerStorage.CreatorHouseTools.Furnish)(house, tier)  ->  list of what was placed
--
-- Every group of the house that has placement points gets a Furnishings folder, so parking a group
-- (House.setStage) parks its equipment with it. What a tier does not have yet is simply left out.
-- The sources are the installed assets: workspace.CreatorHouse.<Family> and the approved desks, PCs
-- and cameras, which are only cloned, never changed. A kitchen is then dressed: kitchenware and an
-- apple stand on the attach points of its counters, island and oven.
return function(house, tier)
	local root = workspace.CreatorHouse
	local t = string.format("%02d", tier)
	local function from(folder, name)
		local f = folder and (typeof(folder) == "Instance" and folder or root:FindFirstChild(folder))
		return f and f:FindFirstChild(name)
	end
	local desk = from(workspace:FindFirstChild("DeskTiersV3"), "DeskTier" .. t)
	local pc
	for _, m in ipairs(workspace:FindFirstChild("PCTiersV3") and workspace.PCTiersV3:GetChildren() or {}) do
		if m.Name:match(t .. "$") then pc = m end
	end
	local camera = from(workspace:FindFirstChild("CameraTiersV10"), "CameraTier" .. t)
	local chair = from("Chairs", "chair-tier-" .. t .. "-v1")
	local stand = from("Stands", "camera-stand-" .. t .. "-v1")
	local oven = from("Ovens", "oven-tier-" .. t .. "-v1")
	local fridge = from("Fridges", "fridge-tier-" .. t .. "-v1")
	local counters = from("Counters", "counter-tier-" .. t .. "-v1")
	local island = from("Counters", "island-tier-" .. t .. "-v1")
	local furnishings = root:FindFirstChild("Furnishings")
	local placed = {}
	for _, group in ipairs(house:GetChildren()) do
		local places = group:FindFirstChild("Places")
		if places then
			local old = group:FindFirstChild("Furnishings")
			if old then old:Destroy() end
			local F = Instance.new("Folder")
			F.Name = "Furnishings"
			local function put(src, cf, name)
				if not src then return nil end
				local m = src:Clone()
				m.Name = name
				m:PivotTo(cf)
				m.Parent = F
				table.insert(placed, group.Name .. "/" .. name)
				return m
			end
			for _, a in ipairs(places:GetChildren()) do
				local cf = a.WorldCFrame
				if a.Name == "Desk" then
					local d = put(desk, cf, "Desk")                  -- the chair and the PC keep their places relative to the desk
					if d and chair then put(chair, cf * desk:GetPivot():ToObjectSpace(chair:GetPivot()), "Chair") end
					if d and pc and (pc:GetPivot().Position - desk:GetPivot().Position).Magnitude < 12 then
						put(pc, cf * desk:GetPivot():ToObjectSpace(pc:GetPivot()), "PC")
					end
				elseif a.Name == "CameraStand" then
					local s = put(stand, cf, "CameraStand")
					local mount = s and s:FindFirstChild("Camera", true)
					if mount and camera then put(camera, mount.WorldCFrame, "Camera") end
				elseif a.Name == "Oven" then put(oven, cf, "Oven")
				elseif a.Name == "Fridge" then put(fridge, cf, "Fridge")
				elseif a.Name == "Island" then put(island, cf, "Island")
				elseif a.Name:match("^Room_") then               -- a furnishing: the module of that name in any furnishing set
					local key = a.Name:match("^Room_(%a+)")
					for _, set in ipairs(furnishings and furnishings:GetChildren() or {}) do
						if set:FindFirstChild(key) then put(set[key], cf, a.Name) break end
					end
				elseif counters and a.Name:match("^Counter_") then
					put(counters:FindFirstChild(a.Name:match("^Counter_(%a+)")), cf, a.Name)
					if a.Name == "Counter_Drawers" then put(counters:FindFirstChild("Main"), cf, "Counter_Extra") end
				end
			end
			F.Parent = group
			-- kitchenware and a food on the attach points of what now stands here
			local function piece(n)
				for _, set in ipairs(root:FindFirstChild("Kitchenware") and root.Kitchenware:GetChildren() or {}) do
					if set:FindFirstChild(n) then return set[n] end
				end
			end
			local function on(host, point, src, turn, shift)
				local at = host and host:FindFirstChild(point, true)
				if not (at and at:IsA("Attachment") and src) then return nil end
				return put(src, at.WorldCFrame * CFrame.new(shift or Vector3.zero) * CFrame.Angles(0, math.rad(turn or 0), 0), "Ware_" .. src.Name)
			end
			local board = on(F:FindFirstChild("Counter_Prep"), "Board", piece("Board"))
			on(board, "On_Board", from("Foods", "food-apple-v1"))
			on(F:FindFirstChild("Counter_Prep"), "Board", piece("Knife"), -20, Vector3.new(1.9, 0, 0.2))
			on(F:FindFirstChild("Counter_Sink"), "Drainer", piece("PlateStack"))
			on(F:FindFirstChild("Counter_Straight"), "Work", piece("Kettle"), 25, Vector3.new(0.9, 0, 0.5))
			on(F:FindFirstChild("Counter_Straight"), "Work", piece("Toaster"), 0, Vector3.new(-1.1, 0, 0.5))
			on(F:FindFirstChild("Island"), "Work1", piece("Bowl"))
			on(F:FindFirstChild("Island"), "Work2", piece("Scales"))
			local pan = on(F:FindFirstChild("Oven"), "Pan3", piece("Saucepan"), 140)
			on(pan, "Lid", piece("Lid"))
			on(F:FindFirstChild("Oven"), "Pan2", piece("FryingPan"), -35)
		end
	end
	return placed
end
