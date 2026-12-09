-- Installs a batch of creator-house assets in Studio (see pipeline/blender/builds/props_batch.py).
-- Kept in the test place as ServerStorage.CreatorHouseTools.Install:
--   require(game.ServerStorage.CreatorHouseTools.Install)(json, batchModel, at)
-- `json` is <batch>.data.json; `batchModel` the inserted Model; `at` where the first asset stands
-- (the rest follow along -X, `pitch` studs apart). Returns a report with every mesh's ids.
--
-- Each asset becomes one Model named by its slug under workspace.CreatorHouse.<Family>, its pivot
-- on the asset's placement point. An asset's (x, y, z) is (-x, z, y) in its Model's frame, so its
-- front (-y) is the Model's -Z. Neon and glass are set; a moving part's pivot is its hinge
-- (attributes HingeAxis, OpenMin, OpenMax); every attach point is an Attachment on the main mesh
-- whose LookVector is the way the attached thing faces.
--
-- A set (an asset with modules): every module is its own Model inside the asset's, pivot on its
-- placement point; the main mesh becomes a module too, called Main, with its placement point under
-- its middle on the wall plane at floor level; an attach point goes on the module it is nearest to on plan.
return function(json, batch, at)
	local DATA = game:GetService("HttpService"):JSONDecode(json)
	local root = workspace.CreatorHouse
	local function map(v) return Vector3.new(-v[1], v[3], v[2]) end
	batch:PivotTo(CFrame.new(0, 200, 0))
	local parts = {}
	for _, d in ipairs(batch:GetDescendants()) do if d:IsA("MeshPart") then parts[d.Name] = d end end
	local report = {}
	for i, a in ipairs(DATA.assets) do
		local main = parts[a.meshes[1].name]
		if not main then table.insert(report, a.slug .. ": MISSING " .. a.meshes[1].name) continue end
		local origin = main.Position - map(a.meshes[1].centre)
		local folder = a.family:sub(1, 1):upper() .. a.family:sub(2)
		local parent = root:FindFirstChild(folder)
		if not parent then parent = Instance.new("Folder") parent.Name = folder parent.Parent = root end
		local old = parent:FindFirstChild(a.slug)
		if old then old:Destroy() end
		local model = Instance.new("Model")
		model.Name = a.slug
		local isSet = false
		for _, m in ipairs(a.meshes) do if m.role == "module" then isSet = true end end
		for _, m in ipairs(a.meshes) do
			local part = parts[m.name]
			if not part then table.insert(report, a.slug .. ": MISSING " .. m.name) continue end
			part.Anchored = true
			part.Material = Enum.Material.SmoothPlastic
			part:SetAttribute("Role", m.role)
			if m.role == "neon" then
				part.Material = Enum.Material.Neon
				part.TextureID = ""
				local k = math.max(m.colour[1], m.colour[2], m.colour[3]) > 1 and 255 or 1      -- modules write 0..255
				part.Color = Color3.new(m.colour[1] / k, m.colour[2] / k, m.colour[3] / k)
				part.CanCollide = false
			end
			if m.transparency then part.Transparency = m.transparency end
			if m.hinge then
				part.PivotOffset = part.CFrame:ToObjectSpace(CFrame.new(origin + map(m.hinge)))
				if m.axis then part:SetAttribute("HingeAxis", map(m.axis)) end
				if m.range then part:SetAttribute("OpenMin", m.range[1]) part:SetAttribute("OpenMax", m.range[2]) end
			end
			part.Parent = model
			if m.role == "module" then              -- a set's module: its own Model inside the asset's, pivot on its placement point
				local sub = Instance.new("Model")
				sub.Name = m.name:sub(#a.prefix + 2)
				part.PivotOffset = part.CFrame:ToObjectSpace(CFrame.new(origin + map(m.place)))
				part.Parent = sub
				sub.PrimaryPart = part
				sub.Parent = model
			end
		end
		for _, m in ipairs(a.meshes) do             -- a module's own moving parts go into its Model
			local part = parts[m.name]
			if part and m.of and model:FindFirstChild(m.of) then part.Parent = model[m.of] end
			if part and isSet and not m.of and (m.role == "neon" or m.role == "glass") then   -- a set's glow: the nearest module's
				local best, far
				for _, o in ipairs(a.meshes) do
					local d = math.sqrt((o.centre[1] - m.centre[1]) ^ 2 + (o.centre[2] - m.centre[2]) ^ 2)
					if (o.role == "module" or o.role == "main") and (not far or d < far) then best, far = o, d end
				end
				if best and best.role == "module" then part.Parent = model[best.name:sub(#a.prefix + 2)] end
			end
		end
		for name, p in pairs(a.attach) do
			local att = Instance.new("Attachment")
			att.Name = name
			local yaw = math.rad(p.yaw or 0)
			local look = a.look
			local dir = {look[1] * math.cos(yaw) - look[2] * math.sin(yaw), look[1] * math.sin(yaw) + look[2] * math.cos(yaw), 0}
			local pos = origin + map(p.at)
			local host, best = main, math.huge
			if isSet then
				for _, m in ipairs(a.meshes) do
					local d = math.sqrt((m.centre[1] - p.at[1]) ^ 2 + (m.centre[2] - p.at[2]) ^ 2)
					if parts[m.name] and (m.role == "module" or m.role == "main") and d < best then host, best = parts[m.name], d end
				end
			end
			att.Parent = host
			att.WorldCFrame = CFrame.lookAt(pos, pos + map(dir))
			if p.note then att:SetAttribute("Note", p.note) end
		end
		if isSet then
			local c = a.meshes[1].centre
			local sub = Instance.new("Model")
			sub.Name = "Main"
			main.PivotOffset = main.CFrame:ToObjectSpace(CFrame.new(origin + map({c[1], 0, 0})))
			main.Parent = sub
			sub.PrimaryPart = main
			sub.Parent = model
			model.WorldPivot = CFrame.new(origin)
		else
			main.PivotOffset = main.CFrame:ToObjectSpace(CFrame.new(origin))      -- (with a PrimaryPart, the model's pivot is that part's)
			model.PrimaryPart = main
		end
		for k, v in pairs(a.info) do if type(v) == "string" or type(v) == "number" then model:SetAttribute(k:sub(1, 1):upper() .. k:sub(2), v) end end
		model:SetAttribute("Slug", a.slug)
		model:SetAttribute("Family", a.family)
		model.Parent = parent
		model:PivotTo(CFrame.new(at + Vector3.new(-(i - 1) * DATA.pitch, 0, 0)))
		local ids = {}
		for _, m in ipairs(a.meshes) do
			local part = parts[m.name]
			if part then table.insert(ids, m.name .. "=" .. part.MeshId:gsub("%D", "") .. "|" .. part.TextureID:gsub("%D", "")) end
		end
		table.insert(report, a.slug .. ": " .. table.concat(ids, "; "))
	end
	batch:Destroy()
	return table.concat(report, "\n")
end
