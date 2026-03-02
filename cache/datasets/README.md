# Dataset Cache Directory

This directory contains cached data for Hugging Face datasets to improve performance and reduce API calls.

## Cache Structure

- `*.pkl` files: Pickled cache files for search results, dataset info, and analysis
- Cache TTL: 1-6 hours depending on data type
- Automatic cleanup: Old cache files are automatically ignored

## Cache Types

1. **Search Results**: Cached for 1 hour
2. **Dataset Info**: Cached for 1 hour  
3. **Quality Analysis**: Cached for 6 hours
4. **Recommendations**: Cached for 6 hours
5. **Comparisons**: Cached for 6 hours

## Cache Keys

Cache keys are generated using MD5 hashes of:
- Search queries and filters
- Dataset IDs
- Operation types

## Storage

- Location: `./cache/datasets/`
- Format: Pickle files
- Naming: `{cache_key}.pkl` for datasets, `analysis_{cache_key}.pkl` for analysis

## Performance Benefits

- Reduced API calls to Hugging Face
- Faster response times for repeated queries
- Lower bandwidth usage
- Better user experience

## Maintenance

Cache files are automatically managed:
- Old files are ignored (not automatically deleted)
- Cache is rebuilt when expired
- No manual intervention required
