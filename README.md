# AllianceHQ Website

The public AllianceHQ website presents the Discord bot and dashboard, including bilingual German and English product information, pricing, support, terms, privacy and legal imprint.

## Static website

This repository is a static GitHub Pages website for [alliance-hq.com](https://alliance-hq.com/). HTML, CSS, JavaScript and image assets are served directly; no build step is required. The site's public Discord integration links are configured in site-config.js.

To preview locally, serve the repository root with a static HTTP server, for example:

    python3 -m http.server 8080

## Tests

With Python 3 and Node.js available, run:

    python3 -m unittest discover -s tests

The checks cover the bilingual pages, contact information, internal links and anchors, assets, JavaScript syntax, sitemap and static HTTP responses.

## Contact and privacy

Support is available through the official [contact page](https://alliance-hq.com/contact.html), including email, Discord and the business telephone. The [privacy notice](https://alliance-hq.com/privacy.html) describes AI-assisted telephone contact with sipgate sona and an email alternative. Further provider information is available from [sipgate sona](https://sona.sipgate.de/dsgvo-ki-telefonie/), including its [data processing agreement](https://sona.sipgate.de/av/) and [subprocessor list](https://sona.sipgate.de/unterauftragnehmer/). Discord handles native Premium App subscription checkout and cancellation; the website's [terms](https://alliance-hq.com/terms.html) include relevant support and consumer-rights information.
