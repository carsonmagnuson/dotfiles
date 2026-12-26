-- Renders markdown in the buffer (headings, checkboxes, tables, code blocks).
-- The cursor line shows the raw text, so editing works as usual. :RenderMarkdown toggle
-- Icons are plain Unicode so they also show in fonts without Nerd Font glyphs (e.g. Blink on iPad).
return {
	"MeanderingProgrammer/render-markdown.nvim",
	ft = { "markdown" },
	dependencies = { "nvim-treesitter/nvim-treesitter", "nvim-tree/nvim-web-devicons" },
	opts = {
		heading = { icons = { "◆ ", "◇ ", "▸ ", "▹ ", "· ", "· " } },
		bullet = { icons = { "•", "◦", "▸", "▹" } },
		checkbox = {
			unchecked = { icon = "☐ " },
			checked = { icon = "☑ ", scope_highlight = "@markup.strikethrough" },
			custom = {
				doing = { raw = "[~]", rendered = "◐ ", highlight = "RenderMarkdownWarn" },
			},
		},
	},
}
