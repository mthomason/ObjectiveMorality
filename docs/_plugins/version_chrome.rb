# frozen_string_literal: true

# Inject the documentation version selector, status notice, and the canonical
# policy for archived copies. The build orchestrator
# (scripts/build_versioned_docs.py) sets these config keys per build:
#
#   versions_menu          array of {label, status, path} entries, newest first
#   version_path           this build's URL prefix ("" for the stable root)
#   version_label          this build's version identifier, e.g. "0.6"
#   version_status         "latest", "unreleased", or "archived"
#   version_release        the release number, e.g. "0.6.0"
#   canonical_version_path when set, canonical links point at the stable root
#                          copy of this page instead of this archived copy
#
# The orchestrator also writes _data/version_pages.json, a map from each
# version path to the page URLs that exist there. The selector uses it so a
# link never points at a page that the destination version does not have: it
# falls back to that version's localized home page instead.
#
# Interface strings live in _data/ui.yml under each locale, so the selector,
# notices, and latest-documentation link follow the reader's language. The
# plugin is overlaid onto tagged documentation trees at build time, so frozen
# release tags gain the same localized chrome without being modified. It is a
# no-op unless versions_menu is present (plain `jekyll serve` is unchanged).

require "cgi"

module ObjectiveMorality
  module VersionChrome
    module_function

    FALLBACKS = {
      "version_nav" => "Documentation version",
      "version_status_latest" => "latest",
      "version_status_unreleased" => "unreleased",
      "version_status_archived" => "archived",
      "version_latest_link" => "View the latest documentation",
      "version_notice_unreleased" =>
        "Unreleased development documentation; it may describe functionality not yet released.",
      "version_notice_archived" => "Archived documentation for the %{version} release.",
    }.freeze

    def escape(value)
      CGI.escapeHTML(value.to_s)
    end

    # The reader's language, taken from the URL first so a stale front-matter
    # value cannot turn a translated page back into English.
    def page_lang(site, page_url)
      return "zh-CN" if page_url.start_with?("/zh/")
      return "es-419" if page_url.start_with?("/es/")

      site.config["lang"] || "en-US"
    end

    # The language home page for a page URL. English pages live at the root;
    # translated pages keep their language prefix so switching versions or
    # following the latest-documentation link preserves the reader's language.
    def language_home(page_url)
      return "/zh/" if page_url.start_with?("/zh/")
      return "/es/" if page_url.start_with?("/es/")

      "/"
    end

    def ui_string(site, lang, key)
      data = site.data["version_ui"]
      table = data.is_a?(Hash) ? data[lang] : nil
      value = table.is_a?(Hash) ? table[key] : nil
      value.nil? ? FALLBACKS.fetch(key, "") : value.to_s
    end

    def display(site, lang, entry)
      status = entry["status"].to_s
      word = ui_string(site, lang, "version_status_#{status}")
      "#{entry["label"]} · #{word}"
    end

    def pages_for(site, version_path)
      data = site.data["version_pages"]
      return nil unless data.is_a?(Hash)

      pages = data[version_path]
      return nil unless pages.is_a?(Array)

      pages.map(&:to_s)
    end

    # The destination for one selector entry. When the current page exists in
    # the destination version, keep it; otherwise fall back to that version's
    # localized home so the selector never produces a broken link.
    def target_for(site, entry_path, page_url)
      pages = pages_for(site, entry_path)
      if pages.nil? || pages.include?(page_url)
        return "#{entry_path}#{page_url}"
      end

      "#{entry_path}#{language_home(page_url)}"
    end

    def menu_html(site, page_url)
      lang = page_lang(site, page_url)
      current_path = site.config["version_path"].to_s
      entries = site.config["versions_menu"]
      items = entries.map do |entry|
        label = escape(display(site, lang, entry))
        path = entry["path"].to_s
        if path == current_path
          %(<span aria-current="page">#{label}</span>)
        else
          href = escape(target_for(site, path, page_url))
          %(<a href="#{href}">#{label}</a>)
        end
      end
      aria = escape(ui_string(site, lang, "version_nav"))
      current = escape(display(site, lang, {
        "label" => site.config["version_label"],
        "status" => site.config["version_status"],
      }))
      <<~HTML
        <nav class="version-nav" aria-label="#{aria}">
          <details class="version-menu">
            <summary><span class="version-current">#{current}</span><span class="chevron" aria-hidden="true">&#9662;</span></summary>
            <div class="version-links">
              #{items.join("\n            ")}
            </div>
          </details>
        </nav>
      HTML
    end

    def notice_html(site, page_url)
      status = site.config["version_status"].to_s
      return "" if status.empty? || status == "latest"

      lang = page_lang(site, page_url)
      text = ui_string(site, lang, "version_notice_#{status}")
      if status == "archived"
        text = text.gsub("%{version}", site.config["version_release"].to_s)
      end
      link_label = escape(ui_string(site, lang, "version_latest_link"))
      href = escape(language_home(page_url))
      <<~HTML
        <div class="version-notice"><p>#{escape(text)} <a href="#{href}">#{link_label}</a></p></div>
      HTML
    end

    STYLE = <<~CSS
      <style>
      .version-nav{display:inline-block;margin-left:.5rem}
      .version-menu{position:relative}
      .version-menu summary{list-style:none;cursor:pointer;display:inline-flex;align-items:center;gap:.35rem;padding:.35rem .55rem;border:1px solid currentColor;border-radius:999px;font-size:.8rem;line-height:1;white-space:nowrap}
      .version-menu summary::-webkit-details-marker{display:none}
      .version-links{position:absolute;right:0;z-index:30;margin-top:.35rem;min-width:10rem;padding:.35rem;border:1px solid;border-radius:.4rem;background:Canvas;color:CanvasText;box-shadow:0 6px 20px rgba(0,0,0,.15)}
      .version-links a,.version-links span{display:block;padding:.35rem .5rem;border-radius:.3rem}
      .version-links a:hover{background:rgba(127,127,127,.15)}
      .version-links span[aria-current]{font-weight:600;opacity:.7}
      .version-notice{margin:0 0 1.25rem;padding:.6rem .8rem;border-left:3px solid currentColor;border-radius:.25rem;background:rgba(127,127,127,.08);font-size:.9rem}
      .version-notice p{margin:0}
      </style>
    CSS

    SCRIPT = <<~HTML
      <script>
      (function () {
        var menus = document.querySelectorAll("details.version-menu");
        if (!menus.length) { return; }
        document.addEventListener("click", function (event) {
          menus.forEach(function (menu) {
            if (menu.open && !menu.contains(event.target)) { menu.open = false; }
          });
        });
      })();
      </script>
    HTML
  end
end

# Point canonical metadata at the stable root copy for an identically
# published archive (for example /0.6 when 0.6 is the latest release), so the
# same documentation is not indexed twice. Historical archives whose content
# differs keep a self-referential canonical URL. This runs for the whole site
# before any page payload is built, so jekyll-seo-tag sees the override.
Jekyll::Hooks.register :site, :pre_render do |site, _payload|
  canonical_path = site.config["canonical_version_path"].to_s
  next if canonical_path.empty?

  site.pages.each do |page|
    page.data["canonical_url"] = "#{site.config["url"]}#{page.url}"
  end
end

Jekyll::Hooks.register :pages, :post_render do |page|
  site = page.site
  menu = site.config["versions_menu"]
  next unless page.output.is_a?(String)
  next unless page.output_ext == ".html"
  next unless menu.is_a?(Array) && !menu.empty?
  next unless page.output.include?('<nav class="lang-nav"')
  next if page.output.include?('class="version-menu"')

  output = page.output

  # Language alternates follow the canonical policy for a duplicate archive.
  canonical_path = site.config["canonical_version_path"].to_s
  unless canonical_path.empty?
    prefix = "#{site.config["url"]}#{canonical_path}"
    output = output.gsub(/<link rel="alternate"[^>]*>/) do |tag|
      tag.gsub("#{prefix}/", "#{site.config["url"]}/")
    end
  end

  output = output.sub(/<main\b[^>]*>/) do |tag|
    tag + ObjectiveMorality::VersionChrome.notice_html(site, page.url)
  end
  output = output.sub('<nav class="lang-nav"') do |tag|
    ObjectiveMorality::VersionChrome.menu_html(site, page.url) + tag
  end
  output = output.sub("</head>", ObjectiveMorality::VersionChrome::STYLE + "</head>")
  output = output.sub("</body>", ObjectiveMorality::VersionChrome::SCRIPT + "</body>")

  page.output = output
end
