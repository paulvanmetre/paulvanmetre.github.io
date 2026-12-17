#!/usr/bin/env python3
"""Generates the DFM Academy site (index + request-quote) from a shared
header/footer template. Content here is a scaffold -- update once Paul's
actual workshop presentation is available (see TODOs below).

Run from anywhere:
    python3 dfm-academy/tools/build.py
"""
import html
import os

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
SITE_DIR = os.path.dirname(TOOLS_DIR)

NAV_ITEMS = [
    ("index.html", "Home"),
    ("request-quote.html", "Request Pricing"),
]

# TODO: replace with a real Formspree form ID (or other form backend) once
# that account exists -- see the account-setup guide.
FORMSPREE_ACTION = "https://formspree.io/f/YOUR_FORM_ID"


def render_page(*, title, description, active, prefix, body_html):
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
</head>
<body>
<header class="site-header">
    <div class="wrap">
        <a class="logo" href="{prefix}index.html"><span class="dfm">DFM</span> <span class="academy">ACADEMY</span></a>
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
        <div>&copy; 2026 DFM Academy &mdash; a program by <a href="https://dfmpartners.com">DFM Partners</a></div>
        <ul class="footer-links">
            <li><a href="mailto:paul@dfmpartners.com">paul@dfmpartners.com</a></li>
        </ul>
    </div>
</footer>
<script src="{prefix}assets/js/main.js"></script>
</body>
</html>
"""


def build_home_page():
    prefix = ""
    body_html = f"""<div class="hero">
    <div class="hero-tagline">
        <h1>Give your clients a reason to never leave.</h1>
        <p>License a ready-to-run Design-for-Manufacturability workshop &mdash; built from 15 years of training 500+ engineers &mdash; and present it under your own shop&rsquo;s name.</p>
    </div>
</div>

<section>
    <div class="wrap">
        <h2 class="section-title">Why machine shops run this</h2>
        <div class="feature-grid">
            <div class="feature">
                <h3>Deepen client relationships</h3>
                <p>Instead of just quoting jobs, you become the shop that teaches clients how to design cheaper parts &mdash; the kind of relationship that doesn&rsquo;t get shopped around on price.</p>
            </div>
            <div class="feature">
                <h3>Win the conversation before the quote</h3>
                <p>Clients who understand DFM send you better drawings. Fewer back-and-forths, fewer redesigns, faster quotes.</p>
            </div>
            <div class="feature">
                <h3>Zero content work for you</h3>
                <p>The deck, speaker notes, and handouts are done. Your team presents; you don&rsquo;t have to become a curriculum developer.</p>
            </div>
        </div>
    </div>
</section>

<section class="alt">
    <div class="wrap">
        <h2 class="section-title">What&rsquo;s in the kit</h2>
        <ul class="kit-list" style="max-width: 640px; margin: 0 auto;">
            <li><span class="check">&#10003;</span> Facilitator-ready slide deck covering tolerancing, geometry, materials, and cost drivers</li>
            <li><span class="check">&#10003;</span> Speaker notes so any engineer on your team can present it, not just you</li>
            <li><span class="check">&#10003;</span> Printable client handouts to leave behind after the session</li>
            <li><span class="check">&#10003;</span> License to present under your own shop&rsquo;s name to your own clients</li>
            <li><span class="check">&#10003;</span> Email templates to invite clients to the workshop</li>
        </ul>
    </div>
</section>

<section>
    <div class="wrap">
        <div class="two-col">
            <img src="{prefix}assets/images/PaulVanMetre.jpg" alt="Paul Van Metre">
            <div class="content-block">
                <h2 class="section-title" style="text-align:left;">Built by Paul Van Metre</h2>
                <p>Paul is the founder of DFM Partners and has trained over 500 engineers in design-for-manufacturability techniques at 20+ companies. DFM Academy packages that same workshop content so your shop can run it directly with your own clients.</p>
            </div>
        </div>
    </div>
</section>

<section class="alt">
    <div class="wrap">
        <div class="cta-banner">
            <h2>Interested in licensing the kit for your shop?</h2>
            <p>Pricing depends on your shop size and how you plan to use it &mdash; tell us a bit about your shop and we&rsquo;ll follow up.</p>
            <a class="btn outline" href="{prefix}request-quote.html">Request Pricing</a>
        </div>
    </div>
</section>
"""
    return render_page(
        title="DFM Academy | License a Client-Facing DFM Workshop",
        description="DFM Academy lets machine shops license a ready-to-run Design-for-Manufacturability workshop to present to their own clients, built by DFM Partners founder Paul Van Metre.",
        active="index.html",
        prefix=prefix,
        body_html=body_html,
    )


def build_request_page():
    prefix = ""
    body_html = f"""<div class="page-header">
    <div class="wrap">
        <h1>Request Pricing</h1>
        <p>Tell us about your shop and we&rsquo;ll follow up with pricing and licensing terms.</p>
    </div>
</div>
<section>
    <div class="wrap">
        <form class="quote-form" action="{FORMSPREE_ACTION}" method="POST">
            <label for="name">Name</label>
            <input id="name" name="name" type="text" required>

            <label for="company">Shop / Company</label>
            <input id="company" name="company" type="text" required>

            <label for="email">Email</label>
            <input id="email" name="email" type="email" required>

            <label for="phone">Phone</label>
            <input id="phone" name="phone" type="tel">

            <label for="size">Shop size (employees)</label>
            <select id="size" name="shop_size">
                <option value="1-10">1&ndash;10</option>
                <option value="11-50">11&ndash;50</option>
                <option value="51-200">51&ndash;200</option>
                <option value="200+">200+</option>
            </select>

            <label for="message">What are you hoping to get out of this?</label>
            <textarea id="message" name="message" placeholder="e.g. We want to run this with our top 10 accounts to strengthen the relationship..."></textarea>

            <button type="submit">Send Request</button>
        </form>
        <p class="form-note">We&rsquo;ll reply within a couple of business days with pricing and next steps.</p>
    </div>
</section>
"""
    return render_page(
        title="Request Pricing | DFM Academy",
        description="Request pricing and licensing terms for the DFM Academy client workshop kit.",
        active="request-quote.html",
        prefix=prefix,
        body_html=body_html,
    )


def main():
    with open(os.path.join(SITE_DIR, "index.html"), "w") as f:
        f.write(build_home_page())
    with open(os.path.join(SITE_DIR, "request-quote.html"), "w") as f:
        f.write(build_request_page())
    print("Generated index.html, request-quote.html")


if __name__ == "__main__":
    main()
