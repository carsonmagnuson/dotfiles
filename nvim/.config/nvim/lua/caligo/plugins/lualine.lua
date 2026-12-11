return {
	"nvim-lualine/lualine.nvim",
	dependencies = { "nvim-tree/nvim-web-devicons" },
	config = function()
		local lualine = require("lualine")
		local lazy_status = require("lazy.status") -- to configure lazy pending updates count

		-- colours come from the catppuccin palette, which colorscheme.lua recolours to the active
		-- `rice` theme; rebuilt on every ColorScheme (so `rice apply` updates running nvims too)
		local function theme()
			local p = require("catppuccin.palettes").get_palette()
			local function mode(accent)
				return {
					a = { bg = accent, fg = p.mantle, gui = "bold" },
					b = { bg = p.mantle, fg = p.text },
					c = { bg = p.mantle, fg = p.text },
				}
			end
			return {
				normal = mode(p.mauve),
				insert = mode(p.green),
				visual = mode(p.pink),
				command = mode(p.yellow),
				replace = mode(p.red),
				inactive = {
					a = { bg = p.surface0, fg = p.overlay0, gui = "bold" },
					b = { bg = p.surface0, fg = p.overlay0 },
					c = { bg = p.surface0, fg = p.overlay0 },
				},
			}
		end

		local function setup()
			lualine.setup({
				options = {
					theme = theme(),
				},
				sections = {
					lualine_x = {
						{
							lazy_status.updates,
							cond = lazy_status.has_updates,
							color = function()
								return { fg = require("catppuccin.palettes").get_palette().peach }
							end,
						},
						{ "encoding" },
						{ "fileformat" },
						{ "filetype" },
					},
				},
			})
		end

		setup()
		vim.api.nvim_create_autocmd("ColorScheme", { callback = setup })
	end,
}
