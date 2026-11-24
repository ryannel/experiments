# Embed the lock explorer

Copy the browser files listed in `files.json` into a static directory on your site, preserving their paths. The films load when a reader opens a lesson. The Blender files and agent skills are only needed for authoring.

For a directory served at `/assets/lock-explorer/`, put this in the article:

```html
<script type="module" src="/assets/lock-explorer/embed.mjs"></script>
<lock-explorer start="pin/mixed-pins" label="Six-pin lock cutaway">
  <a href="/assets/lock-explorer/explorer.html#pin/mixed-pins">Open the lock explorer</a>
</lock-explorer>
```

Omit `start` to open the lock collection. To start at another lesson, copy the text after `#` from its standalone address. For example, `pin/security/key-pin` opens the notched key pin, and `lever/security/detector` opens the detector-lever film. Each of the five other families has a direct link for both of its security studies. Multiple embeds can share the same script and open different lessons.

The element sizes itself to the reader. An iframe isolates the explorer’s styles and navigation from the article. For an editor that only accepts HTML embeds, use an iframe with an explicit height:

```html
<iframe src="/assets/lock-explorer/explorer.html?embed=1#pin/mixed-pins"
        title="Six-pin lock cutaway" loading="lazy" allowfullscreen
        style="width:100%;height:760px;border:0"></iframe>
```

Serve the files over HTTP or HTTPS with byte-range support so readers can seek within a film. When the module is hosted on a different origin from the article, its server must allow cross-origin module requests. The plain iframe only needs the host to permit framing. Open `article-preview.html` in the copied directory to try the module in a narrow article.

The reader includes captioned films for both security features in the wafer, lever, disc, warded and combination sections. The moment menu pauses on the selected contact. Picking and security chapters open with the lock and its cutaway in one film. In the pin-tumbler chapters, the large camera stays on the cylinder at 45° while the second camera follows the same mechanism. The other families place a stationary view of the installed keyway or dial beside the working cutaway. Switching cameras keeps the current time. Labels start hidden. Showing them pauses the film on the cutaway used for the label positions.
