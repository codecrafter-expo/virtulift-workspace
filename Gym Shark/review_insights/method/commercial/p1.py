import csv,sys,json,collections
sys.stdout.reconfigure(encoding='utf-8')
rows=list(csv.DictReader(open('output/leggings_womens/csv/products.csv',encoding='utf-8-sig')))
print(len(rows))
cols=['position','in_default_collection_view','only_in_discount_sort_view','style_sku','colour_sku','title','colour','canonical_colour','range_collection','season','segmentation','fit','garment_length','seam_type','features','labels','promotional_messaging','is_new_release','in_stock','will_restock','price','compare_at_price','discount_percentage','lowest_price','total_inventory','percent_in_stock','percent_in_stock_core_sizes','popularity','created_at','published_at','star_rating','rating_count','review_family','reviews_en_count','bv_average_rating_all_locales','bv_review_count_all_locales','colour_count','fabric_feature_scrunch','sort_pos_relevance','sort_pos_price_low_to_high','sort_pos_newest','sort_pos_highest_discount','filter_discountPercentage','filter_price','promotion_title']
for c in cols:
    vals=collections.Counter(r[c] for r in rows)
    print(c, len(vals), vals.most_common(8))
