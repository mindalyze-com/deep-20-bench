from __future__ import annotations

import json
import re
from datetime import UTC, datetime, timedelta
from html import unescape
from pathlib import Path
from xml.etree import ElementTree

import pytest
from pydantic import ValidationError

from deep20_publication.cli import (
    _application_build_document,
    _edition_route_manifest,
    _publication_build_time,
    _run_rank_changes,
    _static_route_manifest,
    _write_public_data,
    read_publication_config,
)
from deep20_publication.legacy import legacy_dataset_schema_json
from deep20_publication.model_pages import EditionModelPages
from deep20_publication.models import (
    PublicationAppBuildDocument,
    PublicationModelDocument,
    PublicationModelIndexDocument,
    PublishedDataset,
    StaticRouteManifest,
)
from deep20_publication.split import split_publication

REPOSITORY = Path(__file__).resolve().parents[4]
CANONICAL_URL = "https://deep20bench.com/"


def test_generated_data_is_not_stored_in_site_source() -> None:
    source_data = REPOSITORY / "source" / "publication" / "site" / "public" / "data"

    assert not source_data.exists()
    assert (REPOSITORY / "docs" / "data" / "manifest.json").is_file()


def test_search_files_follow_the_static_route_manifest() -> None:
    config = read_publication_config(REPOSITORY / "config/publication.yml")
    bundles = tuple(
        split_publication(_published_dataset(cohort.edition_id)) for cohort in config.cohorts
    )
    route_manifest = _published_routes()
    published_routes = StaticRouteManifest.model_validate_json(
        (REPOSITORY / "docs" / "data" / "routes.json").read_text(encoding="utf-8")
    )
    assert published_routes == route_manifest
    sitemap = REPOSITORY / "docs" / "sitemap.xml"
    document = ElementTree.parse(sitemap)
    locations = tuple(
        element.text
        for element in document.findall(
            ".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc"
        )
    )
    last_modified = tuple(
        element.text
        for element in document.findall(
            ".//{http://www.sitemaps.org/schemas/sitemap/0.9}lastmod"
        )
    )
    expected = tuple(
        CANONICAL_URL if route.canonical_route == "" else (
            f"{CANONICAL_URL}{route.canonical_route}/"
        )
        for route in route_manifest.routes
        if route.sitemap_included
    )
    assert locations == expected
    assert len(locations) == len(expected)
    assert tuple(
        datetime.fromisoformat(value)
        for value in last_modified
        if value is not None
    ) == tuple(
        route.last_modified
        for route in route_manifest.routes
        if route.sitemap_included
    )
    assert sum(
        "/runs/" in location for location in locations if location is not None
    ) == sum(len(bundle.runs) + len(bundle.subjects) + len(bundle.episodes) for bundle in bundles)
    assert (REPOSITORY / "docs" / "robots.txt").read_text(encoding="utf-8") == (
        f"User-agent: *\nAllow: /\n\nSitemap: {CANONICAL_URL}sitemap.xml\n"
    )
    assert (REPOSITORY / "docs" / "CNAME").read_text(encoding="utf-8") == "deep20bench.com\n"


def test_sitemap_dates_follow_published_content_not_build_time() -> None:
    config = read_publication_config(REPOSITORY / "config/publication.yml")
    bundles = {
        cohort.edition_id: split_publication(_published_dataset(cohort.edition_id))
        for cohort in config.cohorts
    }
    completed = {
        document.run.execution_id: document.run.completed_at
        for bundle in bundles.values()
        for document in bundle.runs
    }
    newest = {
        edition_id: max(document.run.completed_at for document in bundle.runs)
        for edition_id, bundle in bundles.items()
    }
    for entry in _published_routes().routes:
        if entry.kind == "run":
            assert entry.execution_id is not None
            assert completed[entry.execution_id] <= entry.last_modified <= newest[entry.edition_id]
        elif entry.execution_id is not None:
            assert entry.last_modified == completed[entry.execution_id]
        elif entry.canonical_route == "about":
            assert entry.last_modified == max(newest.values())
        else:
            assert entry.last_modified == newest[entry.edition_id]


def test_only_changed_ranks_advance_run_dates() -> None:
    document = split_publication(_published_dataset()).leaderboard
    start = datetime(2026, 1, 1, tzinfo=UTC)
    first, second, third = (
        row.model_copy(update={"completed_at": start + timedelta(days=day)})
        for row, day in zip(document.leaderboard[:3], (1, 0, 2), strict=True)
    )
    assert first.execution_id and second.execution_id and third.execution_id
    assert first.rank == 1 and second.rank == 2 and third.rank == 3
    dates = _run_rank_changes(document.model_copy(update={
        "leaderboard": (first, second, third), "runs": (third, first, second),
    }))
    assert dates == {
        first.execution_id: start + timedelta(days=1),
        second.execution_id: start + timedelta(days=1),
        third.execution_id: start + timedelta(days=2),
    }


def test_round_descriptions_match_the_recorded_outcome_and_count() -> None:
    for edition in ("1.0", "1.1"):
        bundle = split_publication(_published_dataset(edition))
        descriptions = {
            (entry.execution_id, entry.target_id, entry.trial_id): entry.description
            for entry in _static_route_manifest(bundle).routes if entry.kind == "episode"
        }
        for doc in bundle.episodes:
            episode = doc.episode
            text = descriptions[doc.execution_id, doc.target_id, doc.trial_id]
            outcome = "identified" if episode.success else "did not identify"
            assert f"{outcome} {episode.subject_name} " in text
            assert f" {episode.counted_questions} counted question" in text


def test_edition_titles_and_descriptions_stay_short() -> None:
    routes = _published_routes().routes
    home = next(entry for entry in routes if entry.route == "editions/1.1")

    assert home.browser_title == "Deep20Bench 1.1: A Twenty Questions AI Benchmark for LLMs"
    assert all(" - Edition " not in entry.browser_title for entry in routes)
    run_titles = [entry.browser_title for entry in routes if entry.kind == "run"]
    assert all(re.search(r" Run, \d{1,2} [A-Z][a-z]{2} \d{4} \| Deep20Bench ", title)
               for title in run_titles)
    assert len(set(run_titles)) == len(run_titles)
    assert all(not entry.description.startswith("Edition ") for entry in routes)
    assert all(
        re.search(r" Edition [0-9.]+\.$", entry.description)
        for entry in routes
        if entry.canonical_route != "about"
    )


def test_sitemap_contains_every_canonical_content_route() -> None:
    bundle = split_publication(_published_dataset())
    routes = _static_route_manifest(bundle).routes
    sitemap_routes = {entry.route for entry in routes if entry.sitemap_included}
    editorial_routes = {
        entry.route for entry in routes if entry.kind in {"home", "editorial"}
    }
    run_routes = {
        f"runs/{run.run.execution_id}" for run in bundle.runs
    }
    subject_routes = {
        f"runs/{subject.execution_id}/subjects/{subject.target_id}"
        for subject in bundle.subjects
    }

    episode_routes = {entry.route for entry in routes if entry.kind == "episode"}
    assert sitemap_routes == editorial_routes | run_routes | subject_routes | episode_routes
    assert len(sitemap_routes) == (
        len(editorial_routes) + len(bundle.runs) + len(bundle.subjects) + len(bundle.episodes)
    )


def test_search_files_are_not_handwritten_site_assets() -> None:
    public = REPOSITORY / "source" / "publication" / "site" / "public"
    assert not (public / "sitemap.xml").exists()
    assert not (public / "robots.txt").exists()
    assert not (public / "CNAME").exists()


def test_execution_components_do_not_import_publication_outputs() -> None:
    execution_root = REPOSITORY / "source" / "execution"

    for source in execution_root.rglob("*.py"):
        assert "deep20_publication" not in source.read_text(encoding="utf-8")


def test_publication_build_time_is_fresh_or_reused_for_verification() -> None:
    before = datetime.now(UTC)
    fresh = _publication_build_time(REPOSITORY, check=False)
    after = datetime.now(UTC)
    committed = _publication_build_time(REPOSITORY, check=True)
    manifest = json.loads(
        (REPOSITORY / "docs" / "data" / "manifest.json").read_text(encoding="utf-8")
    )

    assert before <= fresh <= after
    assert committed == datetime.fromisoformat(manifest["provenance"]["built_at"])


def test_application_build_time_is_fresh_or_reused_for_verification() -> None:
    before = datetime.now(UTC)
    fresh = _application_build_document(REPOSITORY, check=False)
    after = datetime.now(UTC)
    committed = _application_build_document(REPOSITORY, check=True)
    document = PublicationAppBuildDocument.model_validate_json(
        (REPOSITORY / "docs" / "data" / "app-build.json").read_text(encoding="utf-8")
    )

    assert before <= fresh.built_at <= after
    assert committed == document


def test_source_entry_has_no_production_preview_or_duplicate_fallback() -> None:
    entry = (REPOSITORY / "source" / "publication" / "site" / "index.html").read_text(
        encoding="utf-8"
    )

    assert '<div id="app"></div>' in entry
    assert "Local preview" not in entry
    assert "app-loading" not in entry
    assert "static-home" not in entry


def test_generated_homepage_has_prerendered_vue_content() -> None:
    entry = (REPOSITORY / "docs" / "index.html").read_text(encoding="utf-8")
    entry_copy = " ".join(entry.split())

    assert '<html lang="en" data-prerendered="true">' in entry
    assert 'id="route-content" class="page home-page"' in entry
    assert 'content="https://deep20bench.com/og.webp"' in entry
    assert "og.png" not in entry
    assert "How well can AI models play Twenty Questions?" in entry
    assert "public AI benchmark for large language models (LLMs)" in entry
    assert "What the game tests" in entry
    assert "more than the traditional twenty" in entry_copy
    current = _published_dataset("1.1")
    if current.official_runs:
        assert "No complete 1.1 results yet" not in entry_copy
        editions = json.loads(
            (REPOSITORY / "docs" / "data" / "editions.json").read_text(encoding="utf-8")
        )
        slugs = {
            model["model_id"]: model["slug"]
            for edition in editions["editions"] if edition["edition_id"] == "1.1"
            for model in edition["models"]
        }
        for row in current.leaderboard:
            assert f'href="/editions/1.1/models/{slugs[row.model.model_id]}/"' in entry
    else:
        assert "No complete 1.1 results yet" in entry_copy
    assert "Rather yes" in entry_copy
    assert "small first step" not in entry
    assert "not a definitive ranking" not in entry
    assert "https://github.com/mindalyze-com/deep-20-bench/discussions" in entry
    assert "Join discussion" in entry
    assert "How to read the results" in entry
    assert "Same test setup, limited conclusions." in entry
    assert "The Guesser receives only the final answer." in entry_copy
    assert "Deep20Bench needs JavaScript" not in entry
    assert '<script type="application/ld+json">' in entry
    structured_data = [
        json.loads(document)
        for document in re.findall(
            r'<script type="application/ld\+json">(.*?)</script>', entry, re.DOTALL
        )
    ]
    assert [document["@type"] for document in structured_data] == ["Dataset", "WebSite"]
    assert structured_data[0]["license"] == "https://creativecommons.org/licenses/by/4.0/"
    assert structured_data[0]["@id"] == f"{CANONICAL_URL}editions/1.1/#dataset"
    website = structured_data[1]
    site = _published_dataset().site
    assert website["name"] == site.title
    assert website["alternateName"] == site.short_title
    assert website["url"] == CANONICAL_URL
    assert website["@id"] == f"{CANONICAL_URL}#website"
    assert '"alternateName":["Deep20 Bench","D20B"]' in entry
    assert '"keywords":["Deep20Bench","Deep20 Bench","Deep20 benchmark"' in entry
    assert 'rel="canonical" href="https://deep20bench.com/editions/1.1/"' in entry
    assert "deep20-static-home" not in entry
    assert "deep20-structured-data" not in entry
    assert 'id="deep20-page-state" type="application/json"' in entry
    assert "app-loading" not in entry
    assert "Local preview" not in entry
    font_preloads = re.findall(r'<link\s+rel="preload"\s+href="([^"]+)"\s+as="font"', entry)
    assert len(font_preloads) == 2
    for font_url in font_preloads:
        assert font_url.startswith("/_assets/")
        assert (REPOSITORY / "docs" / font_url.lstrip("/")).is_file()


def _published_dataset(edition_id: str = "1.0") -> PublishedDataset:
    source = REPOSITORY / "docs" / "data" / "editions" / edition_id / "deep20bench-v10.json"
    return PublishedDataset.model_validate_json(source.read_text(encoding="utf-8"))


def test_generated_homepages_include_layout_styles_before_javascript() -> None:
    docs = REPOSITORY / "docs"
    for route in ("", "editions/1.0", "editions/1.1"):
        entry = (docs / route / "index.html").read_text(encoding="utf-8")
        head = entry.split("</head>", 1)[0]
        stylesheets = re.findall(r'<link rel="stylesheet"[^>]*href="([^"]+)"', head)
        assert len(stylesheets) == len(set(stylesheets))
        styles = []
        for href in stylesheets:
            assert href.startswith("/_assets/")
            styles.append((docs / href.lstrip("/")).read_text(encoding="utf-8"))
        css = "\n".join(styles)
        for selector in (".home-hero-inner", ".hero-details", ".round-card", ".round-score"):
            assert selector in css
        assert not re.search(r'<link[^>]*href="[^"]*echarts[^"]*\.js"', head)
    assert not (docs / ".vite").exists()


def test_static_route_manifest_covers_sitemap_and_evidence_routes() -> None:
    bundle = split_publication(_published_dataset())
    manifest = _static_route_manifest(bundle)
    routes = {entry.route: entry for entry in manifest.routes}
    editorial_routes = {
        entry.route
        for entry in manifest.routes
        if entry.kind in {"home", "editorial"}
    }
    run_routes = {
        f"runs/{run.run.execution_id}" for run in bundle.runs
    }
    subject_routes = {
        f"runs/{subject.execution_id}/subjects/{subject.target_id}"
        for subject in bundle.subjects
    }

    episode_routes = {entry.route for entry in routes.values() if entry.kind == "episode"}
    assert len(routes) == (12 + len(bundle.runs) + len(bundle.subjects) + len(bundle.episodes))
    assert {
        entry.route for entry in routes.values() if entry.sitemap_included
    } == editorial_routes | run_routes | subject_routes | episode_routes
    assert all(routes[page].sitemap_included for page in (
        "", "results", "results/reliability", "results/cost", "results/time",
        "results/efficiency", "results/compare", "why", "methodology", "about", "data",
    ))
    assert all(
        routes[f"runs/{run.run.execution_id}"].sitemap_included
        for run in bundle.runs
    )
    assert all(routes[route].sitemap_included for route in subject_routes)
    assert routes["story"].canonical_route == "about"
    assert not routes["story"].sitemap_included
    assert all(
        entry.sitemap_included
        for entry in routes.values()
        if entry.kind == "episode"
    )
    assert all(entry.indexable for entry in routes.values())
    with pytest.raises(ValidationError):
        type(manifest.routes[0]).model_validate({
            **manifest.routes[0].model_dump(), "indexable": False,
        })
    assert len({entry.browser_title for entry in routes.values() if entry.kind == "run"}) == len(
        bundle.runs
    )
    assert len({entry.description for entry in routes.values() if entry.kind == "run"}) == len(
        bundle.runs
    )
    assert len(
        {entry.browser_title for entry in routes.values() if entry.kind == "subject"}
    ) == len(bundle.subjects)
    assert len(
        {entry.description for entry in routes.values() if entry.kind == "subject"}
    ) == len(bundle.subjects)


def test_generated_run_subject_and_episode_are_prerendered_and_indexable() -> None:
    bundle = split_publication(_published_dataset())
    run = bundle.runs[0]
    run_route = f"runs/{run.run.execution_id}"
    entry = (REPOSITORY / "docs" / run_route / "index.html").read_text(encoding="utf-8")

    assert '<html lang="en" data-prerendered="true">' in entry
    assert 'class="run-overview-pane pane-scroll"' in entry
    assert run.run.model_name in entry
    assert "Question score" in entry
    assert "95% CI" in entry
    assert "Solved" in entry
    assert "Valid format" in entry
    assert "Guesser cost" in entry
    assert "Total runtime" in entry
    assert 'name="robots"' not in entry
    for subject_summary in run.subjects:
        assert (
            f'href="/{run_route}/subjects/{subject_summary.target_id}/"'
            in entry
        )

    subject_document = bundle.subjects[0]
    subject_route = (
        f"runs/{subject_document.execution_id}/subjects/{subject_document.target_id}"
    )
    subject_entry = (REPOSITORY / "docs" / subject_route / "index.html").read_text(
        encoding="utf-8"
    )
    assert 'name="robots"' not in subject_entry
    assert 'data-prerendered="true"' in subject_entry
    assert 'class="subject-overview-pane"' in subject_entry
    assert subject_document.profile.subject_name in subject_entry
    subject_run = next(
        item for item in bundle.runs if item.run.execution_id == subject_document.execution_id
    )
    subject_heading = re.search(r"<h1\b[^>]*>(.*?)</h1>", subject_entry, re.DOTALL)
    assert subject_heading is not None
    assert subject_run.run.model_name in subject_heading.group(1)
    assert subject_document.profile.subject_name in subject_heading.group(1)
    assert "Average questions" in subject_entry
    assert f"{CANONICAL_URL}{subject_route}/" in {
        element.text
        for element in ElementTree.parse(REPOSITORY / "docs" / "sitemap.xml").findall(
            ".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc"
        )
    }

    episode_document = next(
        episode
        for episode in bundle.episodes
        if episode.execution_id == subject_document.execution_id
        and episode.target_id == subject_document.target_id
    )
    episode_route = (
        f"{subject_route}/episodes/{episode_document.trial_id}"
    )
    episode_entry = (REPOSITORY / "docs" / episode_route / "index.html").read_text(
        encoding="utf-8"
    )
    assert 'data-prerendered="true"' in episode_entry
    assert 'name="robots"' not in episode_entry
    assert 'id="transcript"' in episode_entry
    assert "Questions and answers." in episode_entry
    assert episode_document.episode.subject_name in episode_entry
    page_state = re.search(
        r'<script id="deep20-page-state" type="application/json">(.*?)</script>',
        episode_entry,
        re.DOTALL,
    )
    assert page_state is not None
    assert {document["document_type"] for document in json.loads(page_state.group(1))["documents"]} == {
        "editions", "manifest", "run", "subject", "episode",
    }

    not_found = (REPOSITORY / "docs" / "404.html").read_text(encoding="utf-8")
    assert 'rel="canonical"' not in not_found
    assert 'name="robots"' not in not_found


def test_every_generated_page_is_free_of_crawler_restrictions() -> None:
    for path in (REPOSITORY / "docs").rglob("*.html"):
        html = path.read_text(encoding="utf-8")
        assert not re.search(
            r'<meta\b[^>]*name=["\x27](?:robots|googlebot|bingbot)["\x27]',
            html,
            re.IGNORECASE,
        ), path


def test_all_sitemap_pages_have_unique_metadata_and_are_reachable_from_home() -> None:
    manifest = _published_routes()
    sitemap_routes = tuple(
        entry for entry in manifest.routes if entry.sitemap_included
    )
    html_by_route = {
        entry.route: (
            REPOSITORY / "docs" / entry.route / "index.html"
            if entry.route
            else REPOSITORY / "docs" / "index.html"
        ).read_text(encoding="utf-8")
        for entry in sitemap_routes
    }
    titles: list[str] = []
    descriptions: list[str] = []
    canonicals: list[str] = []
    canonicals_by_path = {entry.route: entry.canonical_route for entry in manifest.routes}
    links: dict[str, set[str]] = {}
    for route, html in html_by_route.items():
        links[route] = {
            canonicals_by_path[path]
            for path in re.findall(r'<a\b[^>]*\bhref="/([^"?#]*?)/?(?=["?#])', html)
            if path in canonicals_by_path
        }
    pending = [canonicals_by_path[""]]
    seen: set[str] = set()
    while pending:
        current = pending.pop()
        if current not in seen:
            seen.add(current)
            pending.extend(links[current] - seen)
    assert seen == html_by_route.keys()

    for entry in sitemap_routes:
        html = html_by_route[entry.route]
        assert html.count('<meta property="og:site_name" content="Deep20Bench" />') == 1
        title = re.search(r"<title>(.*?)</title>", html)
        description = re.search(r'<meta name="description" content="([^"]+)" />', html)
        canonical = re.search(r'<link rel="canonical" href="([^"]+)" />', html)
        assert title is not None
        assert description is not None
        assert canonical is not None
        titles.append(title.group(1))
        descriptions.append(description.group(1))
        canonicals.append(canonical.group(1))
        expected_url = CANONICAL_URL if entry.route == "" else f"{CANONICAL_URL}{entry.route}/"
        assert unescape(description.group(1)) == entry.description
        for tag in ('property="og:description"', 'name="twitter:description"'):
            assert f'<meta {tag} content="{description.group(1)}"' in html
        assert canonical.group(1) == expected_url
        assert 'name="robots"' not in html
        assert 'id="route-content"' in html

    assert len(titles) == len(set(titles)) == len(sitemap_routes)
    assert len(descriptions) == len(set(descriptions)) == len(sitemap_routes)
    assert len(canonicals) == len(set(canonicals)) == len(sitemap_routes)


def test_split_public_data_is_complete_and_removes_stale_files(
    tmp_path: Path,
) -> None:
    dataset = _published_dataset()
    public = tmp_path / "public"
    stale = public / "data" / "runs" / "stale.json"
    stale.parent.mkdir(parents=True)
    stale.write_text("stale", encoding="utf-8")

    app_build = PublicationAppBuildDocument(built_at=datetime(2026, 8, 1, 18, 0, tzinfo=UTC))
    _write_public_data(public, dataset, app_build)

    data = public / "data"
    assert not stale.exists()
    assert (data / "deep20bench-v9.json").is_file()
    assert (data / "deep20bench-v9.schema.json").is_file()
    assert (data / "leaderboard.csv").is_file()
    public_schema = json.loads(
        (data / "deep20bench-v9.schema.json").read_text(encoding="utf-8")
    )
    assert public_schema.pop("$schema") == "https://json-schema.org/draft/2020-12/schema"
    expected_schema = json.loads(legacy_dataset_schema_json())
    expected_schema.pop("$schema")
    assert public_schema == expected_schema
    serialized_schema = json.dumps(public_schema, sort_keys=True)
    for forbidden_field in (
        "call_id",
        "guesser_conversation",
        "subject_snapshot",
        "system_instructions",
        "variation_token",
        "raw_response",
        "oracle_raw_response",
        "oracle_search_results",
        "reviewer_answer",
        "judge_answer",
        "provider_trace",
        "response_id",
        "session_id",
        "cache_key",
        "error_output_preview",
        "error_outputs",
    ):
        assert forbidden_field not in serialized_schema
    manifest = json.loads((data / "manifest.json").read_text(encoding="utf-8"))
    application = json.loads((data / "app-build.json").read_text(encoding="utf-8"))
    leaderboard = json.loads((data / "leaderboard.json").read_text(encoding="utf-8"))
    repeat_averages = json.loads((data / "repeat-averages.json").read_text(encoding="utf-8"))
    assert manifest["document_type"] == "manifest"
    assert manifest["dataset_schema_version"] == 10
    assert application == {
        "document_type": "app_build",
        "schema_version": 1,
        "built_at": "2026-08-01T18:00:00Z",
    }
    assert leaderboard["document_type"] == "leaderboard"
    assert leaderboard["schema_version"] == 4
    first_row = leaderboard["leaderboard"][0]
    assert first_row["ideal_distance_rank"] is not None
    assert first_row["ideal_distance_score"] is not None
    assert first_row["normalized_question_score"] is not None
    assert first_row["normalized_guesser_cost"] is not None
    assert first_row["product_efficiency_rank"] is not None
    csv_header = (data / "leaderboard.csv").read_text(encoding="utf-8").splitlines()[0]
    assert "ideal_distance_rank" in csv_header
    assert "ideal_distance_score" in csv_header
    assert "normalized_question_score" in csv_header
    assert "normalized_guesser_cost" in csv_header
    assert "product_efficiency_rank" in csv_header
    assert repeat_averages["document_type"] == "repeat_averages"
    assert repeat_averages["schema_version"] == 2
    assert len(repeat_averages["averages"]) == sum(
        run.iterations for run in dataset.official_runs if run.question_score is not None
    )
    assert (
        [{key: value for key, value in row.items() if key != "is_latest"}
         for row in leaderboard["leaderboard"]]
        == json.loads((data / "deep20bench-v9.json").read_text(encoding="utf-8"))["leaderboard"]
    )

    run = dataset.official_runs[0]
    first = data / "runs" / run.execution_id / "subjects" / "T-0001"
    second = data / "runs" / run.execution_id / "subjects" / "T-0002"
    assert (first / "episodes" / "trial-001.json").is_file()
    assert (second / "episodes" / "trial-001.json").is_file()
    assert (first / "episodes" / "trial-001.json").read_text(encoding="utf-8") != (
        second / "episodes" / "trial-001.json"
    ).read_text(encoding="utf-8")


def _published_model_pages(edition_id: str) -> EditionModelPages:
    root = REPOSITORY / "docs/data/editions" / edition_id
    index = PublicationModelIndexDocument.model_validate_json(
        (root / "models.json").read_text(encoding="utf-8")
    )
    documents = {
        entry.model.model_id: PublicationModelDocument.model_validate_json(
            (root / "models" / f"{entry.slug}.json").read_text(encoding="utf-8")
        )
        for entry in index.models
    }
    # Model routes follow leaderboard order, as in the build.
    leaderboard = json.loads((root / "leaderboard.json").read_text(encoding="utf-8"))
    return EditionModelPages(
        edition_id=edition_id,
        index=index,
        models=tuple(
            documents[row["model"]["model_id"]]
            for row in leaderboard["leaderboard"]
            if row["model"]["model_id"] in documents
        ),
    )


def _published_routes() -> StaticRouteManifest:
    config = read_publication_config(REPOSITORY / "config/publication.yml")
    datasets = tuple(PublishedDataset.model_validate_json(
        (REPOSITORY / "docs/data/editions" / cohort.edition_id / "deep20bench-v10.json")
        .read_text(encoding="utf-8")
    ) for cohort in config.cohorts)
    pages = tuple(_published_model_pages(cohort.edition_id) for cohort in config.cohorts)
    return _edition_route_manifest(config, datasets, pages)
