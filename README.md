# SujetBacDz — Public legal pages

Privacy Policy and Terms and Conditions for the **SujetBacDz** mobile app (Android / iOS), in Arabic and English.

Live (GitHub Pages):

- Privacy Policy — https://massilpro316.github.io/sujet_bac_dz_public-/privacy-policy.html
- Terms and Conditions — https://massilpro316.github.io/sujet_bac_dz_public-/terms.html

Add `?lang=en` or `?lang=ar` to open a page in a given language.

## Editing

The texts live in [`content/`](content) as Markdown (Arabic block + English block per file).
After editing, regenerate the HTML pages:

```bash
pip install markdown
python3 tools/build.py
```

Remember to update the effective date (`تاريخ السريان` / `Effective date`) in both languages.

Contact: [contact@sujetbacdz.com](mailto:contact@sujetbacdz.com)
