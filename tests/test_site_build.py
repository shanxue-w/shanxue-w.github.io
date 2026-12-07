import shutil
import subprocess
import unittest
import re
import html
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILD_DIR = ROOT / "_site_test"


class MkDocsSiteBuildTest(unittest.TestCase):
    def tearDown(self):
        shutil.rmtree(BUILD_DIR, ignore_errors=True)

    def test_mkdocs_build_renders_homepage_profile_and_publication_card(self):
        result = subprocess.run(
            [
                "mkdocs",
                "build",
                "--strict",
                "--clean",
                "--site-dir",
                str(BUILD_DIR),
            ],
            cwd=ROOT,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout)

        index_html = (BUILD_DIR / "index.html").read_text(encoding="utf-8")
        publications_html = (BUILD_DIR / "publications/index.html").read_text(encoding="utf-8")
        research_html = (BUILD_DIR / "research/index.html").read_text(encoding="utf-8")
        awards_html = (BUILD_DIR / "awards/index.html").read_text(encoding="utf-8")
        sitemap_xml = (BUILD_DIR / "sitemap.xml").read_text(encoding="utf-8")
        robots_path = BUILD_DIR / "robots.txt"
        index_text = html.unescape(re.sub(r"<[^>]+>", "", index_html))
        publications_text = html.unescape(re.sub(r"<[^>]+>", "", publications_html))

        title_match = re.search(r"<title>(.*?)</title>", index_html)
        self.assertIsNotNone(title_match)
        self.assertEqual("Hao Wang · Ph.D. Student in Mathematics, NUS", html.unescape(title_match.group(1)))
        self.assertIn('<meta name="description" content="Hao Wang, Ph.D. student in Mathematics at the National University of Singapore', index_html)
        self.assertIn('<meta name="description"', publications_html)
        self.assertIn('<meta property="og:title" content="Hao Wang · Ph.D. Student in Mathematics, NUS">', index_html)
        self.assertIn('<meta property="og:url" content="https://haowangmath.org/">', index_html)
        self.assertIn('<meta property="og:image" content="https://haowangmath.org/assets/img/hao-wang.jpg">', index_html)
        self.assertIn('<meta name="twitter:card" content="summary">', index_html)
        self.assertIn('<meta property="og:title" content="Publications - Hao Wang">', publications_html)
        json_ld_match = re.search(r'<script type="application/ld\+json">(.*?)</script>', index_html, re.S)
        self.assertIsNotNone(json_ld_match)
        person = json.loads(json_ld_match.group(1))
        self.assertEqual("Person", person["@type"])
        self.assertEqual("Hao Wang", person["name"])
        self.assertEqual("https://haowangmath.org/", person["url"])
        self.assertIn("https://orcid.org/0009-0005-4075-897X", person["sameAs"])
        self.assertIn("https://scholar.google.com/citations?hl=en&user=2jZ-Kq8AAAAJ", person["sameAs"])
        self.assertNotIn("WangHao_CV.pdf", person["sameAs"])
        self.assertNotIn("application/ld+json", publications_html)
        self.assertIn('<link rel="canonical" href="https://haowangmath.org/">', index_html)
        self.assertIn('<link rel="canonical" href="https://haowangmath.org/publications/">', publications_html)
        self.assertIn('<link rel="canonical" href="https://haowangmath.org/research/">', research_html)
        self.assertIn('<link rel="canonical" href="https://haowangmath.org/awards/">', awards_html)
        self.assertIn("<loc>https://haowangmath.org/</loc>", sitemap_xml)
        self.assertIn("<loc>https://haowangmath.org/publications/</loc>", sitemap_xml)
        self.assertIn("<loc>https://haowangmath.org/research/</loc>", sitemap_xml)
        self.assertIn("<loc>https://haowangmath.org/awards/</loc>", sitemap_xml)
        self.assertNotIn("http://haowangmath.org", sitemap_xml)
        self.assertTrue(robots_path.is_file())
        robots_txt = robots_path.read_text(encoding="utf-8")
        self.assertIn("User-agent: *", robots_txt)
        self.assertIn("Allow: /", robots_txt)
        self.assertIn("Sitemap: https://haowangmath.org/sitemap.xml", robots_txt)
        self.assertNotIn("http://haowangmath.org", robots_txt)

        self.assertIn("profile-hero", index_html)
        self.assertNotIn("profile-sidebar", index_html)
        self.assertIn("assets/img/hao-wang.jpg", index_html)
        self.assertNotIn("assets/img/avatar-placeholder.svg", index_html)
        self.assertIn('alt="Photo of Hao Wang"', index_html)
        self.assertTrue((ROOT / "docs/assets/img/hao-wang.jpg").is_file())
        self.assertIn("Hao Wang", index_html)
        self.assertIn("haowang@u.nus.edu", index_html)
        self.assertIn("https://github.com/shanxue-w", index_html)
        self.assertIn('href="https://scholar.google.com/citations?hl=en&user=2jZ-Kq8AAAAJ"', index_html)
        self.assertNotIn('href="https://scholar.google.com/"', index_html)
        self.assertIn("https://www.linkedin.com/in/hao-wang-0531343a5/", index_html)
        self.assertIn("https://orcid.org/0009-0005-4075-897X", index_html)
        self.assertIn("https://www.researchgate.net/profile/Hao-Wang-619", index_html)
        self.assertNotIn("https://orcid.org/my-orcid", index_html)
        self.assertIn('href="mailto:haowang@u.nus.edu"', index_html)
        self.assertIn('aria-label="GitHub"', index_html)
        self.assertIn('aria-label="Google Scholar"', index_html)
        self.assertIn('aria-label="LinkedIn"', index_html)
        self.assertIn('aria-label="ORCID"', index_html)
        self.assertIn('aria-label="ResearchGate"', index_html)
        self.assertNotIn('aria-label="Email"', index_html)
        self.assertIn("<span>ResearchGate</span>", index_html)
        self.assertNotIn("<span>Researchgate</span>", index_html)
        self.assertNotIn("<span>Email</span>", index_html)
        self.assertIn("assets/icons/github.svg", index_html)
        self.assertIn("assets/icons/google-scholar.svg", index_html)
        self.assertIn("assets/icons/linkedin.svg", index_html)
        self.assertIn("assets/icons/orcid.svg", index_html)
        self.assertIn("assets/icons/researchgate.svg", index_html)
        self.assertNotIn("assets/icons/email.svg", index_html)
        self.assertEqual(6, len(re.findall(r'<img class="social-icon"[^>]+ width="18" height="18"', index_html)))
        self.assertIn('<a class="social-link" href="WangHao_CV.pdf" aria-label="CV">', index_html)
        self.assertIn("assets/icons/cv.svg", index_html)
        self.assertTrue((BUILD_DIR / "WangHao_CV.pdf").is_file())
        self.assertEqual((ROOT / "WangHao_CV.pdf").read_bytes(), (BUILD_DIR / "WangHao_CV.pdf").read_bytes())
        self.assertNotIn("font-awesome.min.css", index_html)
        self.assertNotIn('class="fa ', index_html)
        site_css = (BUILD_DIR / "assets/css/site.css").read_text(encoding="utf-8")
        researchgate_svg = (ROOT / "docs/assets/icons/researchgate.svg").read_text(encoding="utf-8")
        self.assertNotIn("<text", researchgate_svg)
        self.assertNotIn("<rect", researchgate_svg)
        self.assertIn("M19.586 0c", researchgate_svg)
        self.assertIn('fill="#00ccbb"', researchgate_svg)
        self.assertIn("align-items: center", site_css)
        self.assertIn("inline-size: 18px", site_css)
        self.assertIn("block-size: 18px", site_css)
        self.assertIn("min-height: 34px", site_css)
        self.assertIn(".social-icon", site_css)
        self.assertIn("object-fit: cover", site_css)
        self.assertIn("structure-preserving operator learning methods", index_text)
        self.assertNotIn('id="education"', index_html)
        self.assertNotIn('id="research-interests"', index_html)
        self.assertIn("Ph.D. Student", index_html)
        self.assertIn("Department of Mathematics", index_html)
        self.assertIn("National University of Singapore", index_html)
        self.assertNotIn("undergraduate student", index_html.lower())
        self.assertNotIn("Incoming Ph.D.", index_html)
        self.assertIn("supervised by Prof. Zhenning Cai", index_text)
        self.assertIn('href="https://blog.nus.edu.sg/matcz/">Prof. Zhenning Cai</a>', index_html)
        self.assertIn("I received my B.S. in Mathematics and Applied Mathematics from Zhejiang University in 2026.", index_text)
        self.assertIn("conservation, positivity, entropy dissipation, and geometric structure", index_text)
        self.assertIn("kinetic equations and conservation laws", index_text)
        about_pos = index_html.index('id="about"')
        selected_pos = index_html.index('id="selected-publications"')
        news_pos = index_html.index('id="news"')
        self.assertLess(about_pos, selected_pos)
        self.assertLess(selected_pos, news_pos)
        self.assertNotIn("Continued work on structure-preserving operator learning and scientific machine learning", index_text)
        self.assertIn(
            "2026.08 — Started my Ph.D. studies in Mathematics at the National University of Singapore.",
            index_text,
        )
        self.assertNotIn("Will begin Ph.D. studies", index_text)
        self.assertIn("Learning missing physics from legacy simulators with alternating neural integrators", index_text)
        self.assertIn('href="https://doi.org/10.1038/s41467-026-74002-2">DOI</a>', index_html)
        self.assertIn("LGNO: A Local-Global Neural Operator for Hyperbolic Conservation Laws", index_text)
        self.assertIn('href="https://arxiv.org/abs/2606.18221">arXiv</a>', index_html)
        self.assertIn("Graduated from Zhejiang University with a B.S. in Mathematics and Applied Mathematics.", index_text)
        self.assertIn("2026.07 — Graduated from Zhejiang University", index_text)
        self.assertIn(
            "Received the Chu Kochen Scholarship, the highest honor bestowed upon Zhejiang University students.",
            index_text,
        )
        self.assertIn("2025.10 — Received the Chu Kochen Scholarship", index_text)
        self.assertNotIn("One manuscript on learning missing physics from legacy simulators was accepted.", index_text)
        phd_news_pos = index_text.index("Started my Ph.D. studies in Mathematics")
        published_news_pos = index_text.index("Our paper Learning missing physics")
        lgno_news_pos = index_text.index("Our preprint LGNO:")
        graduation_news_pos = index_text.index("Graduated from Zhejiang University")
        scholarship_news_pos = index_text.index("Received the Chu Kochen Scholarship")
        self.assertLess(phd_news_pos, graduation_news_pos)
        self.assertLess(graduation_news_pos, published_news_pos)
        self.assertLess(published_news_pos, lgno_news_pos)
        self.assertLess(lgno_news_pos, scholarship_news_pos)
        self.assertNotIn("GPA:", index_html)
        self.assertNotIn("Relevant coursework", index_html)
        self.assertNotIn("Download PDF", index_html)
        self.assertFalse((BUILD_DIR / "files" / "WangHao_CV.pdf").exists())
        self.assertNotIn("+86 152 7099 8779", index_html)
        self.assertIn('href="publications/">Publications</a>', index_html)
        self.assertIn('href="research/">Research</a>', index_html)
        self.assertIn('href="awards/">Awards</a>', index_html)

        self.assertNotIn("publication-card", index_html)
        self.assertIn("Selected Publications", index_html)
        selected_html = index_html[selected_pos:news_pos]
        self.assertEqual(3, selected_html.count('<li class="pub-item'))
        nature_pos = selected_html.index("Learning missing physics from legacy simulators")
        lgno_selected_pos = selected_html.index("LGNO: A local–global neural operator")
        boltzmann_pos = selected_html.index("Learning the Boltzmann Collision Operator")
        self.assertLess(nature_pos, lgno_selected_pos)
        self.assertLess(lgno_selected_pos, boltzmann_pos)
        self.assertEqual(3, selected_html.count('<span class="pub-me">Hao Wang</span>'))
        self.assertIn('<a href="publications/">All publications →</a>', selected_html)
        self.assertNotIn("Hao Wang and Qi Tang", selected_html)
        self.assertNotIn("assets/img/publication-placeholder.svg", index_html)
        self.assertIn("Learning missing physics from legacy simulators with alternating neural integrators", index_html)
        self.assertIn("Hao Wang, Qinghe Wang, Caiyou Yuan, and Kailiang Wu.", index_text)
        self.assertNotIn("Accepted, 2026", index_html)
        self.assertNotIn("Abstract", index_html)

        # Selected-publication cards: figure + badge, Scholar/Paper/Code links,
        # and a citation count only when Google Scholar reports one.
        publications_data = json.loads((ROOT / "data/publications.json").read_text(encoding="utf-8"))
        selected_entries = sorted(
            (e for s in publications_data["sections"] for e in s["entries"] if isinstance(e.get("selected"), int)),
            key=lambda e: e["selected"],
        )
        cards = re.findall(r'<li class="pub-item[^"]*">(.*?)</li>', selected_html, re.S)
        self.assertEqual(len(selected_entries), len(cards))
        for entry, card in zip(selected_entries, cards):
            self.assertIn(entry["title"], card)
            image = entry["image"]
            self.assertTrue((ROOT / "docs" / image).is_file(), image)
            self.assertTrue((BUILD_DIR / image).is_file(), image)
            self.assertIn(f'<img src="{image}" alt="{html.escape(entry["image_alt"])}" loading="lazy">', card)
            self.assertIn(f'<span class="pub-badge">{entry["badge"]}</span>', card)
            self.assertIn('class="pub-summary"', card)
            for label, url in entry["links"].items():
                self.assertIn(f'<a href="{html.escape(url)}">{label}</a>', card)
            scholar = entry.get("scholar", {})
            if scholar.get("url"):
                self.assertIn(f'<a href="{html.escape(scholar["url"])}">Google Scholar</a>', card)
            if scholar.get("citations"):
                self.assertIn(f">Citations: {scholar['citations']}</a>", card)
            else:
                self.assertNotIn("Citations:", card)
        self.assertIn(".pub-item.has-figure", site_css)
        self.assertIn(">Paper<", index_html)
        self.assertIn(">Code<", index_html)
        self.assertNotIn("Citations:", publications_html)

        self.assertNotIn("publication-card", publications_html)
        self.assertNotIn("publication-placeholder.svg", publications_html)
        self.assertIn("<ol>", publications_html)
        self.assertIn('id="preprints"', publications_html)
        self.assertIn('id="journal-articles"', publications_html)
        preprints_pos = publications_html.index('id="preprints"')
        journal_articles_pos = publications_html.index('id="journal-articles"')
        self.assertLess(preprints_pos, journal_articles_pos)
        self.assertIn("LGNO: A local–global neural operator for hyperbolic conservation laws", publications_html)
        self.assertIn("Hao Wang, Chi-Wang Shu, and Qi Tang. In revision, 2026.", publications_text)
        self.assertNotIn("JCP, submitted", publications_text)
        self.assertNotIn("Hao Wang and Qi Tang.", publications_text)
        self.assertNotIn("double-blind", publications_text)
        self.assertIn("Learning missing physics from legacy simulators with alternating neural integrators", publications_html)
        self.assertIn(
            "Hao Wang, Qinghe Wang, Caiyou Yuan, and Kailiang Wu. "
            "Nature Communications 17, 7877 (2026). DOI.",
            publications_text,
        )
        self.assertIn(
            "<strong>Nature Communications</strong> <strong>17</strong>, 7877 (<strong>2026</strong>).",
            publications_html,
        )
        self.assertIn(
            '<a href="https://doi.org/10.1038/s41467-026-74002-2">DOI</a>',
            publications_html,
        )
        self.assertNotIn("Accepted, 2026", publications_text)
        self.assertNotIn("Article in press", publications_text)
        self.assertIn("In revision, <strong>2026</strong>.", publications_html)
        self.assertIn('<ol start="3">', publications_html)
        self.assertNotIn("Title withheld", publications_html)
        self.assertEqual(3, publications_html.count('<span class="pub-me">Hao Wang</span>'))
        self.assertEqual(3, publications_html.count('class="pub-title'))
        self.assertNotIn("li > strong:first-child { font-size: 1.13rem", site_css)
        lgno_pos = publications_text.index("LGNO: A local–global neural operator for hyperbolic conservation laws")
        accepted_publication_pos = publications_text.index("Learning missing physics from legacy simulators with alternating neural integrators")
        self.assertLess(lgno_pos, accepted_publication_pos)
        self.assertNotIn("H. Wang", publications_text)
        self.assertNotIn("Q. Tang", publications_text)

        self.assertIn("Research Intern, Georgia Institute of Technology", research_html)
        self.assertIn("https://tangqi.github.io/", research_html)
        self.assertIn("Supervisor: <a href=\"https://tangqi.github.io/\">Prof. Qi Tang</a>", research_html)
        self.assertIn("2025.12-2026.04", research_html)
        self.assertIn("2025.07-2025.08", research_html)
        self.assertIn("2024.03-2025.05", research_html)
        self.assertIsNone(
            re.search(
                r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{4}\b",
                index_html + research_html + awards_html,
            )
        )
        self.assertNotIn("2026.4", index_html)
        self.assertNotIn("Mentor:", index_html)
        self.assertNotIn("Remote Research Collaborator", index_html)
        self.assertNotIn("Early 2025 - Present", index_html)
        self.assertNotIn("*** Add File", research_html)
        self.assertNotIn("Chu Kochen Scholarship", research_html)
        self.assertNotIn("Honors &amp; Awards", research_html)
        self.assertNotIn("Fourier Analysis Reading Group", research_html)
        self.assertIn("Chu Kochen Scholarship", awards_html)
        self.assertIn("Fourier Analysis Reading Group", awards_html)
        self.assertIn('data-goatcounter="https://haowangmath.goatcounter.com/count"', index_html)
        self.assertIn("https://gc.zgo.at/count.js", index_html)

        site_js = (BUILD_DIR / "assets/js/site.js").read_text(encoding="utf-8")
        self.assertIn("window.__pageViews", site_js)
        self.assertIn("/counter/", site_js)

    def test_cv_tex_mentions_nus_phd(self):
        cv_tex = (ROOT / "WangHao_CV.tex").read_text(encoding="utf-8")

        self.assertIn("Ph.D. Student, Department of Mathematics", cv_tex)
        self.assertIn("National University of Singapore", cv_tex)
        self.assertIn("2026.08-Present", cv_tex)
        self.assertIn("Advisor: Prof. Zhenning Cai", cv_tex)
        self.assertIn("+65 8936 6932", cv_tex)
        self.assertNotIn("+86 152 7099 8779", cv_tex)
        self.assertNotIn("gmail.com", cv_tex)
        self.assertNotIn("double-blind", cv_tex)
        self.assertIn(r"\selectfont Hao Wang", cv_tex)
        self.assertIn("2022.09-2026.06", cv_tex)
        self.assertNotIn("Incoming Ph.D.", cv_tex)

    def test_publications_markdown_is_generated_from_data(self):
        result = subprocess.run(
            ["python3", "scripts/generate_publications.py", "--check"],
            cwd=ROOT,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_cv_tex_is_synced_with_homepage_research_updates(self):
        cv_tex = (ROOT / "WangHao_CV.tex").read_text(encoding="utf-8")

        self.assertIn("Learning missing physics from legacy simulators with alternating neural integrators", cv_tex)
        self.assertIn("Qinghe Wang, Caiyou Yuan, Kailiang Wu", cv_tex)
        self.assertNotIn("Manuscript accepted", cv_tex)
        self.assertIn(r"\textit{Nature Communications} \textbf{17}, 7877 (2026)", cv_tex)
        self.assertIn("arXiv:2606.18221", cv_tex)
        self.assertIn("arXiv:2611.28864", cv_tex)
        self.assertIn("Faculty of Science Dean's Graduate Fellowship", cv_tex)
        self.assertNotIn('"', cv_tex)
        self.assertIn("Research Intern", cv_tex)
        self.assertIn("Georgia Institute of Technology", cv_tex)
        self.assertIn("2025.12-2026.04", cv_tex)
        self.assertIn("2025.07-2025.08", cv_tex)
        self.assertIn("2024.03-2025.05", cv_tex)
        self.assertIn("2022.09-2026.06", cv_tex)
        self.assertIsNone(re.search(r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{4}\b", cv_tex))
        self.assertNotIn("2026.4", cv_tex)
        self.assertIn("Supervisor: Prof. Qi Tang", cv_tex)
        self.assertNotIn("Mentor", cv_tex)
        self.assertNotIn("hrefWithoutArrow", cv_tex)
        self.assertNotIn("https://tangqi.github.io/", cv_tex)
        self.assertNotIn("https://sites.google.com/site/klwuhomepage/", cv_tex)
        self.assertNotIn("https://person.zju.edu.cn/wangheyu", cv_tex)
        self.assertNotIn("Remote Research Collaborator", cv_tex)
        self.assertNotIn("Early 2025", cv_tex)


if __name__ == "__main__":
    unittest.main()
