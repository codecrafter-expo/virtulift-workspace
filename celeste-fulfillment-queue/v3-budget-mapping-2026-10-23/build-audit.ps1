$ErrorActionPreference = 'Stop'
$planPath = Join-Path $PSScriptRoot '../sinophant-mapping-2026-10-20/connection-work/mapping-plan.json'
$plan = Get-Content -LiteralPath $planPath -Raw | ConvertFrom-Json
$live = (Get-Content -LiteralPath (Join-Path $PSScriptRoot 'shopify-live-baseline.json') -Raw | ConvertFrom-Json).data.product
$observations = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'supplier-observations.json') -Raw | ConvertFrom-Json

if ($live.id -ne 'gid://shopify/Product/8021469331507' -or $live.handle -ne 'ultrasculpt-high-waisted-tummy-control-leggings-v3-0') {
    throw 'Wrong Shopify product.'
}
if ($live.variants.pageInfo.hasNextPage -or $live.variants.nodes.Count -ne 96 -or $plan.Count -ne 96) {
    throw 'Incomplete 96-variant baseline or plan.'
}
$liveById = @{}
foreach ($v in $live.variants.nodes) { $liveById[$v.id.Split('/')[-1]] = $v }
if (($live.variants.nodes.sku | Sort-Object -Unique).Count -ne 96 -or ($live.variants.nodes | Where-Object { -not $_.sku }).Count) {
    throw 'Shopify SKUs are missing or duplicated.'
}

# Ignore direct-link redirects. Later checked selections supersede transient hover labels.
$offers = @{}
foreach ($o in ($observations | Sort-Object checkedAt)) {
    if (-not $o.asin -or -not $o.price) { continue }
    if ($o.requestedAsin -match '^B[A-Z0-9]{9}$' -and $o.requestedAsin -ne $o.asin) { continue }
    $offers[$o.asin] = $o
}
$rows = foreach ($r in $plan) {
    $v = $liveById[[string]$r.shopify_variant_id]
    if (-not $v -or $v.sku -ne $r.shopify_sku) { throw "Variant/SKU drift: $($r.shopify_variant_id)" }
    $options = @{}
    foreach ($o in $v.selectedOptions) { $options[$o.name] = $o.value }
    if ($options.Color -ne $r.store_color -or $options.Length -ne $r.store_length -or $options.Size -ne $r.store_size) {
        throw "Option drift: $($r.shopify_variant_id)"
    }
    $offer = $offers[$r.selected_asin]
    $price = $null
    $priceStatus = 'NO_CURRENT_UNDER_CAP_MATCH'
    $checkedAt = ''
    if ($offer) {
        if ($offer.color -ne $r.supplier_color -or $offer.size -ne $r.supplier_size) {
            throw "Supplier option mismatch: $($r.selected_asin)"
        }
        $price = [decimal]($offer.price -replace '[^0-9.]','')
        $checkedAt = $offer.checkedAt
        if ($price -le 8.99) { $priceStatus = 'ITEM_PRICE_AT_OR_BELOW_8_99' }
        else { $priceStatus = 'ITEM_PRICE_OVER_8_99' }
    }
    [pscustomobject]@{
        shopify_variant_id = $r.shopify_variant_id
        shopify_sku = $v.sku
        color = $r.store_color
        length = $r.store_length
        size = $r.store_size
        prior_candidate_brand = $r.supplier_brand
        prior_candidate_asin = $r.selected_asin
        supplier_color = $r.supplier_color
        supplier_size = $r.supplier_size
        supplier_length = $r.supplier_length
        amazon_item_price_usd = $price
        price_status = $priceStatus
        checked_at_utc = $checkedAt
        fit_comparison = $r.fit_comparison
        color_comparison = $r.color_comparison
        source_url = $r.source_url
        price_cap_basis = 'AMAZON_ITEM_PRICE_ONLY'
        excluded_costs = 'TAX_SUPPLIER_SHIPPING_AUTODS_FEES'
        connection_status = 'NOT_SAVED'
        monitoring_gate = 'NO_VERIFIED_OFF_THROUGHOUT_CONNECTION_PATH'
    }
}
$passing = @($rows | Where-Object price_status -eq 'ITEM_PRICE_AT_OR_BELOW_8_99')
$summary = [ordered]@{
    product_id = $live.id
    handle = $live.handle
    status = $live.status
    variant_count = $rows.Count
    unique_skus = ($rows.shopify_sku | Sort-Object -Unique).Count
    current_item_price_pass_rows = $passing.Count
    current_item_price_pass_child_asins = ($passing.prior_candidate_asin | Sort-Object -Unique).Count
    rows_without_verified_under_cap_match = $rows.Count - $passing.Count
    saved_autods_connections_this_run = 0
    shopify_mutations_this_run = 0
    monitoring_changes_this_run = 0
    purchases_this_run = 0
    price_cap_usd = 8.99
    price_cap_basis = 'AMAZON_ITEM_PRICE_ONLY'
    excluded_costs = @('tax', 'supplier_shipping', 'autods_fees')
    price_cap_enforced = $false
    monitoring_must_remain_off_throughout = $true
    isolated_connection_test_authorized = $false
    safe_connection_path_verified = $false
    validation = 'PASS: all 96 current variant IDs, option tuples and SKUs match prior plan; every accepted observed supplier option matches its planned color and size.'
}
if ($passing.Count -ne 58 -or $summary.current_item_price_pass_child_asins -ne 18) {
    throw 'Unexpected coverage count; review before publishing this audit.'
}
function Write-Utf8Lf([string]$Name, [string]$Text) {
    $content = $Text.Replace("`r`n", "`n").TrimEnd() + "`n"
    [IO.File]::WriteAllText((Join-Path $PSScriptRoot $Name), $content, [Text.UTF8Encoding]::new($false))
}
Write-Utf8Lf 'variant-audit-NOT-AN-IMPORT.csv' (($rows | ConvertTo-Csv -NoTypeInformation) -join "`n")
Write-Utf8Lf 'variant-audit.json' ($rows | ConvertTo-Json -Depth 8)
Write-Utf8Lf 'validation.json' ($summary | ConvertTo-Json -Depth 5)
$summary | ConvertTo-Json -Depth 5
