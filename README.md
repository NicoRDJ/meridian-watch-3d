# Meridian No. 01 · watch product page

A product page for a fictional watch maker. The watch, including its movement, is modelled in Python and rendered in Blender.

> Concept project: the brand, product, prices and specifications are fictional. Nothing is for sale.

![Preview](docs/preview.jpg)

## What is in it

- **Live dial:** render layers stacked in the browser, with hands turned to your local time.
- **Configurator:** case, dial and strap, a case-back engraving preview and a shareable link.
- **Exploded view** driven by the scroll, down to wheels, balance and rotor.
- **Ticking sound** generated with the Web Audio API.
- **Reservation flow** (demo, nothing is sent anywhere).
- Plain HTML, CSS and JavaScript. No framework, no build step.

## Run it

```bash
python3 -m http.server 8000
```

Regenerate the images with `sh tools/build-assets.sh` (needs Blender, `cwebp` and Node with Playwright).
