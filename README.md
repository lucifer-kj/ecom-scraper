# Google Maps Business Scraper

A robust web scraper for extracting business information from Google Maps search results. Built for deployment on Apify platform.

## Features

- ✅ Extracts comprehensive business data
- ✅ Anti-scraping measures (user-agent rotation, random delays)
- ✅ Data validation
- ✅ Error handling and logging
- ✅ Scrolls through all results automatically
- ✅ JSON output format
- ✅ Ready for Apify deployment

## Extracted Data Fields

- **Business Name**: The official name of the business
- **Address**: Full business address
- **Phone Number**: Contact phone number
- **Website**: Business website URL
- **Business Start Date**: Founding year or "in business since" information
- **Extracted At**: Timestamp of when data was scraped

## Installation

### For Apify Platform

1. Create a new Actor on Apify
2. Upload all files to the Actor:
   - `src/main.py` (main scraper code)
   - `requirements.txt`
   - `Dockerfile`
   - `.actor/actor.json`
   - `.actor/input_schema.json`
   - `README.md`

3. Build the Actor
4. Run with your desired search URL

### For Local Development

```bash
# Install dependencies
pip install apify selenium

# Set up Apify locally
apify init

# Copy files to project directory
# Run locally
apify run
```

## Usage

### Input Configuration

The scraper accepts the following input parameters:

```json
{
  "searchUrl": "https://www.google.com/maps/search/Brisbane+books",
  "headless": true
}
```

**Parameters:**
- `searchUrl` (required): Full Google Maps search URL
- `headless` (optional): Run browser in headless mode (default: true)

### Example URLs

```
https://www.google.com/maps/search/Brisbane+books
https://www.google.com/maps/search/Sydney+restaurants
https://www.google.com/maps/search/Melbourne+cafes
https://www.google.com/maps/search/New+York+gyms
```

### Output Format

The scraper outputs data in JSON format:

```json
[
  {
    "business_name": "Example Bookstore",
    "address": "123 Main St, Brisbane QLD 4000, Australia",
    "phone_number": "+61 7 1234 5678",
    "website": "https://example-bookstore.com",
    "business_start_date": "In business for 15 years",
    "extracted_at": "2025-09-29T10:30:00"
  }
]
```

## Project Structure

```
google-maps-scraper/
├── src/
│   └── main.py              # Main scraper code
├── .actor/
│   ├── actor.json           # Apify Actor configuration
│   └── input_schema.json    # Input schema definition
├── Dockerfile               # Docker configuration
├── requirements.txt         # Python dependencies
└── README.md               # Documentation
```

## Anti-Scraping Measures

The scraper implements several techniques to avoid detection:

1. **User-Agent Rotation**: Randomly selects from multiple user agents
2. **Random Delays**: Mimics human behavior with variable wait times
3. **Anti-Detection Setup**: Disables automation flags in Chrome
4. **Realistic Scrolling**: Gradual scrolling to load results naturally

## Error Handling

The scraper includes comprehensive error handling:

- Graceful failure for missing data fields
- Retry logic for network issues
- Detailed logging at each step
- Data validation before storage

## Limitations

- Google Maps may block requests if scraping too aggressively
- Some business fields may not be available for all listings
- The scraper respects Google's robots.txt and Terms of Service
- Recommended to add delays between runs

## Best Practices

1. **Rate Limiting**: Don't scrape too many searches in quick succession
2. **Respectful Scraping**: Use appropriate delays between requests
3. **Data Validation**: Always verify extracted data quality
4. **Monitoring**: Check logs for any issues or blocked requests

## Troubleshooting

### Common Issues

**Issue**: No results extracted
- **Solution**: Check if the search URL is valid and returns results manually

**Issue**: Browser not loading
- **Solution**: Ensure Docker has enough memory allocated (minimum 2GB)

**Issue**: Data fields missing
- **Solution**: Some businesses may not have all fields; this is normal

**Issue**: Blocked by Google
- **Solution**: Increase delays, use residential proxies, or reduce scraping frequency

## Legal Considerations

This scraper is for educational and research purposes. Users are responsible for:

- Complying with Google's Terms of Service
- Respecting robots.txt directives
- Following local data protection laws (GDPR, CCPA, etc.)
- Obtaining proper authorization before scraping

## Support

For issues or questions:
- Check the Apify documentation: https://docs.apify.com
- Review Selenium documentation: https://selenium-python.readthedocs.io
- Contact the developer

## License

Apache-2.0

## Changelog

### Version 1.0.0 (2025-09-29)
- Initial release
- Basic scraping functionality
- Anti-detection measures
- Data validation
- Apify integration