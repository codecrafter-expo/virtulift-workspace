-- Phase 1 storage schema (subset of the report's §5).
-- SEPARATE from BrandSearch: own schema, own tables, no shared FKs.
-- Run once against the Supabase Postgres before the first capture.
--
-- Object storage (Supabase Storage bucket = STORAGE_BUCKET) holds the
-- content-addressed blobs: html, css (computed + authored), screenshots, assets.
-- Postgres holds the manifest + token tables and the *_ref pointers into storage.

create schema if not exists competitor_capture;
set search_path = competitor_capture, public;

-- ---------------------------------------------------------------------------
create table if not exists brands (
    id                bigint generated always as identity primary key,
    domain            text not null unique,
    name              text,
    platform          text,                         -- "shopify" in Phase 1
    captured_first_at timestamptz not null default now()
);

-- ---------------------------------------------------------------------------
create table if not exists pages (
    id           bigint generated always as identity primary key,
    brand_id     bigint not null references brands(id) on delete cascade,
    url          text not null,
    page_type    text not null,                     -- homepage | pdp | plp | cart
    captured_at  timestamptz not null default now(),
    ua           text not null,
    locale       text not null,
    viewport_set jsonb not null,                    -- {"mobile":390,"desktop":1440}
    status       text not null,                     -- ok | blocked | partial
    status_hash  text,                              -- hash of normalized page state (P4 change-detection)
    unique (brand_id, url, page_type)
);

-- ---------------------------------------------------------------------------
create table if not exists sections (
    id                 bigint generated always as identity primary key,
    page_id            bigint not null references pages(id) on delete cascade,
    section_index      int not null,
    role               text,                          -- header|hero|product-grid|footer|...
    struct_hash        text not null,                 -- structure-only hash (P3/P4)
    content_hash       text not null,                 -- structure + text/asset content hash
    html_ref           text,                          -- storage ref (content-addressed)
    css_computed_ref   text,                          -- fidelity layer
    css_authored_ref   text,                          -- intent layer (matched/authored rules)
    screenshot_390_ref text,
    screenshot_1440_ref text,
    token_map          jsonb not null default '{}'::jsonb,   -- {raw_value -> our_token}
    our_tokens         text[] not null default '{}',
    rebuild_manifest   jsonb not null default '{}'::jsonb,
    unique (page_id, section_index)
);

-- ---------------------------------------------------------------------------
-- brand_id NULL => cross-brand aggregate token (e.g. "common activewear palette").
create table if not exists tokens (
    id         bigint generated always as identity primary key,
    brand_id   bigint references brands(id) on delete cascade,
    scope      text not null,                         -- "brand" | "cross-brand"
    kind       text not null,                         -- color|font-size|line-height|spacing|radius|shadow
    our_token  text not null,                         -- color.neutral.0, space.200, radius.sm, ...
    raw_values text[] not null default '{}'
);
create unique index if not exists tokens_brand_kind_token_uniq
    on tokens (coalesce(brand_id, -1), kind, our_token);

-- ---------------------------------------------------------------------------
create table if not exists assets (
    sha256      text primary key,
    mime        text,
    bytes       bigint,
    storage_ref text not null
);

-- ---------------------------------------------------------------------------
create table if not exists section_assets (
    section_id bigint not null references sections(id) on delete cascade,
    sha256     text   not null references assets(sha256),
    primary key (section_id, sha256)
);

-- ---------------------------------------------------------------------------
create index if not exists pages_brand_idx        on pages(brand_id);
create index if not exists sections_page_idx       on sections(page_id);
create index if not exists sections_struct_idx     on sections(struct_hash);
create index if not exists sections_content_idx    on sections(content_hash);
create index if not exists tokens_brand_idx        on tokens(brand_id);
create index if not exists section_assets_sha_idx  on section_assets(sha256);
