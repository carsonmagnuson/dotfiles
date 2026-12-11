-- Catppuccin, recoloured to the active `rice` theme: its palette (~/.config/hypr/rice-colors.lua) is
-- passed as colour overrides. `rice apply` calls _G.rice_reload() in every running nvim.
local function palette()
	local ok, t = pcall(dofile, vim.fn.expand("~/.config/hypr/rice-colors.lua"))
	if not ok or type(t) ~= "table" then
		return {}
	end
	local p = {}
	for k, v in pairs(t) do
		if k ~= "shadow" then
			p[k] = "#" .. v
		end
	end
	return p
end

local function setup()
	require("catppuccin").setup({
		flavour = "macchiato",
		transparent_background = true,
		color_overrides = { macchiato = palette() },
		integrations = { cmp = true, harpoon = true, mason = true, alpha = true },
	})
	vim.cmd([[colorscheme catppuccin]])
end

_G.rice_reload = function()
	setup()
	return 1
end

return {
	"catppuccin/nvim",
	name = "catppuccin",
	priority = 1000,
	config = setup,
}
