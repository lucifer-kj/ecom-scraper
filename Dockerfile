# Use Apify's base image with Chrome
FROM apify/actor-python-selenium:3.11

# Copy source code
COPY . ./

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Run the scraper
CMD ["python", "-m", "src.main"]
