--[[
JamNova: create (or reuse) the container every environment is built inside.
Run with execute_luau, datamodel_type = "Edit". Set SLUG first.
Everything the environment artist makes goes under Workspace.JamNova_<slug>, so the work is
easy to find, hide, move or delete, and nothing else in the place is touched.
]]
local SLUG = "REPLACE_ME"

local workspace = game:GetService("Workspace")
local root = workspace:FindFirstChild("JamNova_" .. SLUG)
local created = false
if not root then
	root = Instance.new("Folder")
	root.Name = "JamNova_" .. SLUG
	root:SetAttribute("JamNovaSlug", SLUG)
	root.Parent = workspace
	created = true
end
for _, name in { "Greybox", "Terrain", "Structures", "Props", "Foliage", "Lighting" } do
	if not root:FindFirstChild(name) then
		local folder = Instance.new("Folder")
		folder.Name = name
		folder.Parent = root
	end
end
game:GetService("ChangeHistoryService"):SetWaypoint("JamNova: container " .. SLUG)
return { path = root:GetFullName(), created = created }
