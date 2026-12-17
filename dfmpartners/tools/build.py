#!/usr/bin/env python3
"""Generates every page of the DFM Partners site: the 4 core pages
(index/about/services/contact) plus the newsletter archive index and
51 individual post pages, all from a single shared header/footer template.

Run from anywhere:
    python3 dfmpartners/tools/build.py

Post content comes from posts.json / posts_index.csv (parsed out of the
original dfmpartners.com raw HTML archive). Core page copy is the real
copy from that same archive, transcribed below.
"""
import csv
import html
import json
import os
import re

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
SITE_DIR = os.path.dirname(TOOLS_DIR)
NEWSLETTERS_DIR = os.path.join(SITE_DIR, "newsletters")
IMAGES_DIR = os.path.join(SITE_DIR, "assets", "images")

NAV_ITEMS = [
    ("index.html", "Home"),
    ("about.html", "About"),
    ("services.html", "Services"),
    ("ebook.html", "Ebook"),
    ("newsletters/index.html", "Resources"),
    ("contact.html", "Contact"),
]

# These stay fully free as samples/SEO; everything else becomes a teaser
# that points at the ebook. Adjust freely -- this is a judgment call, not
# a technical constraint.
FREE_SLUGS = {
    "reeling-over-radii",
    "wall-vs-floor-radii",
    "a-few-things-about-material",
    "tolerances",
    "threaded-holes-overview",
    "case-study-1",
    "what-type-of-shop-is-your-shop",
}


def render_page(*, title, description, active, prefix, body_html, extra_head=""):
    nav_links = []
    for href, label in NAV_ITEMS:
        full_href = prefix + href
        cls = ' class="active"' if href == active else ""
        nav_links.append(f'<li><a href="{full_href}"{cls}>{label}</a></li>')
    nav_html = "\n            ".join(nav_links)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="stylesheet" href="{prefix}assets/css/style.css">
{extra_head}</head>
<body>
<header class="site-header">
    <div class="wrap">
        <a class="logo" href="{prefix}index.html"><span class="dfm">DFM</span> <span class="partners">PARTNERS</span></a>
        <button class="nav-toggle" aria-label="Toggle navigation">&#9776;</button>
        <nav class="main-nav">
            <ul>
            {nav_html}
            </ul>
        </nav>
    </div>
</header>

{body_html}

<footer class="site-footer">
    <div class="wrap">
        <div>&copy; 2014&ndash;2018 DFM Partners</div>
        <ul class="footer-links">
            <li><a href="mailto:paul@dfmpartners.com">paul@dfmpartners.com</a></li>
            <li><a href="tel:+13605106160">+1 (360) 510-6160</a></li>
        </ul>
    </div>
</footer>
<script src="{prefix}assets/js/main.js"></script>
</body>
</html>
"""


# Every post in the archive ends with WordPress theme chrome that got
# scraped in as body text: a "Share this post Facebook Twitter LinkedIn
# Google+" line (sometimes prefixed "pro tips") followed by a "Related
# posts" list. Cut everything from that marker onward.
SHARE_BOILERPLATE = re.compile(
    r"(pro tips\s*)?Share this post\s*Facebook\s*Twitter\s*LinkedIn\s*Google\+",
    re.IGNORECASE,
)


def clean_body(body):
    cleaned = []
    for block in body:
        if block["type"] == "p":
            m = SHARE_BOILERPLATE.search(block["text"])
            if m:
                lead = block["text"][: m.start()].strip()
                if lead:
                    cleaned.append({"type": "p", "text": lead})
                break  # rest of the post is theme chrome, not content
        cleaned.append(block)
    return cleaned


def render_block(block, prefix):
    btype = block["type"]
    if btype == "p":
        return f"<p>{html.escape(block['text'])}</p>"
    if btype == "heading":
        level = block.get("level", "h3")
        return f"<{level}>{html.escape(block['text'])}</{level}>"
    if btype == "list":
        items = "\n".join(f"<li>{html.escape(i)}</li>" for i in block["items"])
        return f"<ul>\n{items}\n</ul>"
    if btype == "image":
        fname = block["src"].split("/")[-1]
        if not os.path.isfile(os.path.join(IMAGES_DIR, fname)):
            # A couple of images 404 on the original live site too (see README);
            # nothing to embed for those, so drop the block.
            return ""
        img_path = f"{prefix}assets/images/{fname}"
        alt = html.escape(block.get("alt") or "")
        caption = f"<figcaption>{alt}</figcaption>" if alt else ""
        return f'<figure><img src="{img_path}" alt="{alt}" loading="lazy">{caption}</figure>'
    return ""


def format_date(iso_date):
    # "2008-10-01T00:00:00-07:00" -> "October 2008"
    year, month = iso_date[:4], iso_date[5:7]
    months = ["", "January", "February", "March", "April", "May", "June",
              "July", "August", "September", "October", "November", "December"]
    return f"{months[int(month)]} {year}"


def render_locked_panel(prefix):
    return f"""<div class="locked-panel">
        <div class="locked-icon">&#128274;</div>
        <h3>Keep reading in the DFM Partners Ebook</h3>
        <p>This topic continues &mdash; plus dozens more just like it, organized and expanded &mdash; in the full ebook.</p>
        <a class="btn" href="{prefix}ebook.html">Get the Ebook</a>
    </div>"""


def build_post_pages(posts, ordered_slugs):
    prefix = "../"
    for idx, slug in enumerate(ordered_slugs):
        post = posts[slug]
        cleaned = clean_body(post["body"])
        is_free = slug in FREE_SLUGS

        if is_free:
            body_blocks = "\n".join(render_block(b, prefix) for b in cleaned)
        else:
            # Teaser: the first paragraph only, then a paywall CTA.
            teaser = next((b for b in cleaned if b["type"] == "p"), None)
            teaser_html = render_block(teaser, prefix) if teaser else ""
            body_blocks = teaser_html + "\n" + render_locked_panel(prefix)

        prev_slug = ordered_slugs[idx - 1] if idx > 0 else None
        next_slug = ordered_slugs[idx + 1] if idx < len(ordered_slugs) - 1 else None
        prev_link = f'<a class="prev" href="{prev_slug}.html">&larr; {html.escape(posts[prev_slug]["title"])}</a>' if prev_slug else "<span></span>"
        next_link = f'<a class="next" href="{next_slug}.html">{html.escape(posts[next_slug]["title"])} &rarr;</a>' if next_slug else "<span></span>"

        badge = "" if is_free else '<span class="lock-badge">&#128274; Ebook preview</span>'
        body_html = f"""<div class="wrap">
    <a class="back-link" href="index.html">&larr; Back to Resources</a>
    <div class="post-header">
        <div class="post-meta">{format_date(post["date"])} {badge}</div>
        <h1>{html.escape(post["title"])}</h1>
    </div>
</div>
<section class="tight">
    <div class="post-body">
        {body_blocks}
    </div>
    <div class="post-nav">
        {prev_link}
        {next_link}
    </div>
</section>
"""
        page = render_page(
            title=f'{post["title"]} | DFM Partners',
            description=post["title"],
            active="newsletters/index.html",
            prefix=prefix,
            body_html=body_html,
        )
        with open(os.path.join(NEWSLETTERS_DIR, f"{slug}.html"), "w") as f:
            f.write(page)


def build_archive_index(index_rows):
    prefix = "../"
    by_year = {}
    for row in reversed(index_rows):  # newest first
        year = row["date"][:4]
        by_year.setdefault(year, []).append(row)

    years_html = []
    for year in sorted(by_year, reverse=True):
        items = "\n".join(
            f'<li><a href="{row["slug"]}.html">{html.escape(row["title"])}'
            f'{"" if row["slug"] in FREE_SLUGS else " &#128274;"}</a>'
            f'<span class="archive-date">{format_date(row["date"])}</span></li>'
            for row in by_year[year]
        )
        years_html.append(f"""<div class="archive-year">
    <h2>{year}</h2>
    <ul class="archive-list">
        {items}
    </ul>
</div>""")

    body_html = f"""<div class="page-header">
    <div class="wrap">
        <h1>Resources</h1>
        <p>{len(FREE_SLUGS)} free samples from {len(index_rows)} DFM topics, October 2008 &ndash; May 2017. &#128274; marks a chapter that&rsquo;s in the full ebook.</p>
    </div>
</div>
<section class="tight">
    <div class="wrap">
        <div class="cta-banner">
            <h2>Want all {len(index_rows)}, organized into one reference?</h2>
            <p>The DFM Partners Ebook collects every topic here into 8 parts you can actually use at your desk.</p>
            <a class="btn outline" href="{prefix}ebook.html">See the Ebook</a>
        </div>
    </div>
</section>
<section class="tight">
    <div class="wrap">
        {"".join(years_html)}
    </div>
</section>
"""
    page = render_page(
        title="Resources | DFM Partners",
        description="Free design-for-manufacturability articles and case studies from DFM Partners, plus the full DFM Ebook.",
        active="newsletters/index.html",
        prefix=prefix,
        body_html=body_html,
    )
    with open(os.path.join(NEWSLETTERS_DIR, "index.html"), "w") as f:
        f.write(page)


def build_home_page():
    prefix = ""
    body_html = f"""<div class="hero">
    <img src="{prefix}assets/images/COVER-DFM2-1050.png" alt="DFM Partners &mdash; end mill cutting aluminum" width="943" height="400">
    <div class="hero-tagline">
        <h1>We relentlessly remove cost from your manufactured products &mdash; and train your engineers to do the same.</h1>
    </div>
</div>

<section>
    <div class="wrap">
        <div class="feature-grid">
            <div class="feature">
                <h3>DFM Consulting With Your Engineers</h3>
                <p>DFM Partners will engage deeply with your design and mechanical engineers to discover hidden design-driven manufacturing costs. Typical savings range between 10&ndash;50% for incredible ROI.</p>
            </div>
            <div class="feature">
                <h3>Process Optimization</h3>
                <p>We routinely work with our clients&rsquo; contract manufacturers to reduce manufacturing costs through reduced cycle time, increased quality yield and reduced direct costs. We have helped clients save millions of dollars using our detailed approach to process optimization.</p>
            </div>
            <div class="feature">
                <h3>DFM Training and Workshops</h3>
                <p>We have hosted more than 30 DFM workshops for 500+ engineers at leading companies across the world. These hands-on workshops are loaded with relevant information to help improve your products immediately.</p>
            </div>
            <div class="feature">
                <h3>3D and 2D Design Review</h3>
                <p>Let us review your 3D CAD and 2D drawings to uncover unnecessary cost drivers. We have yet to find a design that can&rsquo;t be improved for both cost reduction and manufacturability.</p>
            </div>
        </div>
    </div>
</section>

<section class="alt tight">
    <div class="wrap">
        <blockquote class="pull-quote">
            &ldquo;I thoroughly enjoyed your class. Thanks for enlightening me and I&rsquo;m sure a few others. I do not have extensive machining experience and thoroughly appreciate your sharing your vast knowledge of real issues that present common manufacturability problems and foster poor design.&rdquo;
            <cite>&mdash; D.K., Lockheed Martin</cite>
        </blockquote>
    </div>
</section>

<section>
    <div class="wrap">
        <div class="cta-banner">
            <h2>Put 15 years of DFM tips on your desk.</h2>
            <p>The DFM Partners Ebook organizes everything we&rsquo;ve learned into one reference your whole team can use.</p>
            <a class="btn outline" href="{prefix}ebook.html">Get the Ebook</a>
            <a class="btn outline" href="{prefix}contact.html">Talk to us about consulting</a>
        </div>
        <p style="text-align:center; margin: 28px 0 0; color: var(--muted);">
            Run a machine shop? License our client-facing DFM workshop through
            <a href="https://dfmacademy.com">DFM Academy</a>.
        </p>
    </div>
</section>
"""
    return render_page(
        title="DFM Partners | Design for Manufacturability Consulting",
        description="DFM Partners helps engineering teams remove cost from machined parts through design-for-manufacturability consulting, process optimization, and hands-on training.",
        active="index.html",
        prefix=prefix,
        body_html=body_html,
    )


def build_about_page():
    prefix = ""
    body_html = f"""<div class="page-header">
    <div class="wrap"><h1>About</h1></div>
</div>
<section>
    <div class="wrap">
        <div class="two-col">
            <img src="{prefix}assets/images/PaulVanMetre.jpg" alt="Paul Van Metre" width="289" height="289">
            <div class="content-block">
                <p>Paul Van Metre is the founder of DFM Partners. With decades of experience intimately involved with the design and manufacturing of custom and mass produced products, Paul brings an unmatched level of expertise to cost reduction through design and process optimization.</p>
                <p>Paul has worked in all levels of the product development chain &mdash; from design engineer, machinist, and CNC programmer, to educator, trainer, and president of a medium-size manufacturing company. This broad base of experience helps bring a balanced approach to cost reduction through design and process optimization, one that is particularly effective and provides concrete results fast.</p>
                <p>Paul has trained over 500+ engineers in DFM techniques and consulted on thousands of mechanical designs. In several recent projects, Paul helped reduce the cost of high-volume consumer electronics products by several million dollars per year through detailed design and process optimization.</p>
                <p>Contact us at <a href="mailto:paul@dfmpartners.com">paul@dfmpartners.com</a> or <a href="tel:+13605106160">+1 (360) 510-6160</a> to discuss your needs.</p>
            </div>
        </div>
    </div>
</section>
"""
    return render_page(
        title="About Paul Van Metre | DFM Partners",
        description="Paul Van Metre, founder of DFM Partners, has trained 500+ engineers in design-for-manufacturability and consulted on thousands of mechanical designs.",
        active="about.html",
        prefix=prefix,
        body_html=body_html,
    )


def build_services_page():
    prefix = ""
    body_html = f"""<div class="page-header">
    <div class="wrap"><h1>Services</h1></div>
</div>
<section>
    <div class="wrap">
        <div class="two-col reverse">
            <div class="content-block">
                <p>DFM Partners can help with design and process optimization to drastically reduce the cost and lead time of your manufactured parts. We have decades of experience in the trenches designing, programming and machining parts and assemblies. We have trained over 500 engineers at 20+ companies on how to reduce the cost of their machined parts and assemblies with innovative Lean DFM techniques.</p>
                <p><strong>A few things we are really good at:</strong></p>
                <ul>
                    <li>Design For Manufacturability of machined parts</li>
                    <li>Process optimization for mass production</li>
                    <li>Working with your suppliers to dramatically reduce cost</li>
                    <li>Training your engineers to design lower-cost parts</li>
                    <li>Reviewing your 3D and 2D drawings for cost savings</li>
                </ul>
            </div>
            <img src="{prefix}assets/images/Superstructure-Part-Deux.jpg" alt="Superstructure machined part" width="500" height="363">
        </div>
        <div class="cta-banner" style="margin-top: 40px;">
            <h2>Want to see what this looks like on your parts?</h2>
            <p>Send us a drawing or model and let&rsquo;s talk about what&rsquo;s driving cost.</p>
            <a class="btn outline" href="{prefix}contact.html">Contact us</a>
        </div>
    </div>
</section>
"""
    return render_page(
        title="Services | DFM Partners",
        description="Design for manufacturability consulting, process optimization, supplier collaboration, engineering training, and 3D/2D drawing review from DFM Partners.",
        active="services.html",
        prefix=prefix,
        body_html=body_html,
    )


EBOOK_PARTS = [
    ("Part 1 — Tolerancing & Drawings", [
        "Tolerances", "Bilateral vs. Unilateral Tolerances", "Making Simple Drawings",
        "Title Block Tolerances", "Title Block Tolerances Revisited",
        "Composite Tolerances of Feature Patterns", "Undimensioned Features Revisited",
        "Tolerancing on the Long Tail",
    ]),
    ("Part 2 — Geometry That Drives Cost: Radii, Walls, Floors", [
        "Reeling over Radii", "Wall vs. Floor Radii", "Optimal Corner Radii",
        "Corner Radii Gotchas", "Designing Thin Walls", "Designing Thin Floors",
        "Impossible Features",
    ]),
    ("Part 3 — Materials & Stock", [
        "A Few Things about Material", "Raw Material Sizes", "Aluminum Mania",
        "Designing and Machining Plastic Parts",
    ]),
    ("Part 4 — Threads, Holes & Undercuts", [
        "Threaded Holes Overview", "Threads and Plating", "OD Threads",
        "Thread Depths", "Undercuts", "Countersinks and Chamfers",
    ]),
    ("Part 5 — Surface Finish, Coatings & O-Rings", [
        "Anodizing and Chemical Conversion Coating", "Total Surface Profile",
        "Surface Roughness", "Surface Roughness Case Study", "Machined Engraving",
    ]),
    ("Part 6 — How Your Part Gets Made: Machines & Cutting Tools", [
        "Overview of CNC Machines (Part 1)", "Overview of Turning Centers",
        "Cutting Tools Overview #1 — Milling", "Cutting Tools Overview #2 — Turning",
        "5-Axis Machine Tool Technology",
    ]),
    ("Part 7 — Case Studies in Action", [
        "Case Study #1", "Case Study #2", "Case Study #3", "Case Study #4",
        "Flower Vase Case Study",
    ]),
    ("Part 8 — The Business of DFM: Process, Suppliers, Mindset", [
        "Symbiotic Supply Chain Design Strategies", "What Type of Shop Is Your Shop?",
        "Simplify Your Design", "What Is Your DFM Process?", "Mating Parts",
        "Learning from Our Mistakes", "Humility in Business", "O-Rings",
    ]),
]


def build_ebook_page():
    prefix = ""
    parts_html = []
    for part_title, chapters in EBOOK_PARTS:
        chapter_items = "\n".join(f"<li>{html.escape(c)}</li>" for c in chapters)
        parts_html.append(f"""<div class="toc-part">
    <h3>{html.escape(part_title)}</h3>
    <ul>{chapter_items}</ul>
</div>""")

    body_html = f"""<div class="page-header">
    <div class="wrap">
        <h1>The DFM Partners Ebook</h1>
        <p>15 years of design-for-manufacturability tips, organized into one reference &mdash; 8 parts, 48 chapters.</p>
    </div>
</div>

<section>
    <div class="wrap">
        <div class="two-col">
            <div class="book-cover">
                <span class="book-cover-kicker">DFM PARTNERS</span>
                <span class="book-cover-title">Design for Manufacturability</span>
                <span class="book-cover-subtitle">A Machinist&rsquo;s Field Guide to Cutting Cost Before It&rsquo;s Cut Into Metal</span>
                <span class="book-cover-author">Paul Van Metre</span>
            </div>
            <div class="content-block">
                <p>Every one of these chapters started life as a monthly newsletter, road-tested on real engineering teams. This edition reorganizes them by topic &mdash; tolerancing, geometry, materials, threads, finishes, machines, case studies, and the business side of DFM &mdash; so you can find the answer you need instead of scrolling a blog archive.</p>
                <p>One customer saved over <strong>$100,000</strong> on a single part number over two years from just a few minutes of work based on a tip like the ones inside.</p>
                <div class="price-box">
                    <div class="price">$29</div>
                    <a class="btn" href="mailto:paul@dfmpartners.com?subject=Notify%20me%20when%20the%20DFM%20Ebook%20launches">Notify Me At Launch</a>
                    <p class="price-note">Instant PDF download once the ebook ships. Pricing subject to change.</p>
                </div>
            </div>
        </div>
    </div>
</section>

<section class="alt">
    <div class="wrap">
        <h2 class="section-title">Table of Contents</h2>
        <div class="toc-grid">
            {"".join(parts_html)}
        </div>
    </div>
</section>

<section>
    <div class="wrap">
        <div class="cta-banner">
            <h2>Want a free preview first?</h2>
            <p>Read full sample chapters &mdash; no email required &mdash; in the Resources section.</p>
            <a class="btn outline" href="{prefix}newsletters/index.html">Read free samples</a>
        </div>
    </div>
</section>
"""
    return render_page(
        title="DFM Partners Ebook | Design for Manufacturability Reference",
        description="The DFM Partners Ebook: 48 chapters of design-for-manufacturability tips and case studies, organized into one reference.",
        active="ebook.html",
        prefix=prefix,
        body_html=body_html,
    )


def build_contact_page():
    prefix = ""
    body_html = f"""<div class="page-header">
    <div class="wrap"><h1>Contact</h1><p>Let&rsquo;s talk about where cost is hiding in your parts.</p></div>
</div>
<section>
    <div class="wrap">
        <div class="contact-grid">
            <div class="contact-card">
                <h3>Get in touch</h3>
                <a class="big-link" href="mailto:paul@dfmpartners.com">paul@dfmpartners.com</a>
                <a class="big-link" href="tel:+13605106160">+1 (360) 510-6160</a>
                <p>Reach out directly to discuss a project, a workshop, or a design review.</p>
            </div>
            <div class="contact-card">
                <h3>DFM Partners Ebook</h3>
                <p>If your company designs machined parts, the ebook puts 15 years of design-for-manufacturability tips in one place. One customer saved over <strong>$100,000</strong> on a single part number over two years from just a few minutes of work based on a tip like the ones inside.</p>
                <a class="btn" href="{prefix}ebook.html">See the Ebook</a>
                <p style="margin-top:16px;"><a href="{prefix}newsletters/index.html">Browse free sample topics &rarr;</a></p>
            </div>
        </div>
    </div>
</section>
"""
    return render_page(
        title="Contact | DFM Partners",
        description="Contact DFM Partners to discuss a design-for-manufacturability project, or subscribe to the free newsletter.",
        active="contact.html",
        prefix=prefix,
        body_html=body_html,
    )


def main():
    with open(os.path.join(TOOLS_DIR, "posts.json")) as f:
        posts = json.load(f)
    with open(os.path.join(TOOLS_DIR, "posts_index.csv")) as f:
        index_rows = list(csv.DictReader(f))

    ordered_slugs = [row["slug"] for row in index_rows]  # chronological, oldest first

    os.makedirs(NEWSLETTERS_DIR, exist_ok=True)
    build_post_pages(posts, ordered_slugs)
    build_archive_index(index_rows)

    with open(os.path.join(SITE_DIR, "index.html"), "w") as f:
        f.write(build_home_page())
    with open(os.path.join(SITE_DIR, "about.html"), "w") as f:
        f.write(build_about_page())
    with open(os.path.join(SITE_DIR, "services.html"), "w") as f:
        f.write(build_services_page())
    with open(os.path.join(SITE_DIR, "ebook.html"), "w") as f:
        f.write(build_ebook_page())
    with open(os.path.join(SITE_DIR, "contact.html"), "w") as f:
        f.write(build_contact_page())

    print(f"Generated {len(ordered_slugs)} newsletter pages + archive index in {NEWSLETTERS_DIR}")
    print("Generated index.html, about.html, services.html, contact.html")


if __name__ == "__main__":
    main()
