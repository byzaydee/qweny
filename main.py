#!/usr/bin/env python3
"""
Local Business Scraper - Main Entry Point

A tool for scraping local business information from Google Maps and Yelp.
"""

import argparse
import sys
import logging
from typing import List, Dict

from scrapers.google_maps import GoogleMapsScraper
from scrapers.yelp import YelpScraper
from utils.exporter import Exporter
from utils.helpers import setup_logging, validate_query
import config


def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description='Scrape local business information from Google Maps or Yelp',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --source google --query "restaurants in Jakarta" --limit 50
  %(prog)s --source yelp --query "cafes in Bandung" --output results.json
  %(prog)s --source google --query "shops in Surabaya" --format xlsx
        """
    )
    
    parser.add_argument(
        '--source', '-s',
        type=str,
        choices=['google', 'yelp'],
        default='google',
        help='Data source to scrape (default: google)'
    )
    
    parser.add_argument(
        '--query', '-q',
        type=str,
        required=True,
        help='Search query (e.g., "restaurants in Jakarta")'
    )
    
    parser.add_argument(
        '--limit', '-l',
        type=int,
        default=config.DEFAULT_LIMIT,
        help=f'Maximum number of results to return (default: {config.DEFAULT_LIMIT})'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        default='businesses',
        help='Output filename without extension (default: businesses)'
    )
    
    parser.add_argument(
        '--format', '-f',
        type=str,
        choices=['csv', 'json', 'xlsx', 'all'],
        default='csv',
        help='Output format (default: csv)'
    )
    
    parser.add_argument(
        '--no-headless',
        action='store_true',
        help='Run browser in visible mode (for debugging)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose output (debug mode)'
    )
    
    return parser.parse_args()


def get_scraper(source: str, headless: bool = True):
    """Get the appropriate scraper based on source"""
    if source == 'google':
        return GoogleMapsScraper(headless=headless)
    elif source == 'yelp':
        return YelpScraper(headless=headless)
    else:
        raise ValueError(f"Unsupported source: {source}")


def main():
    """Main entry point"""
    args = parse_arguments()
    
    # Setup logging
    log_level = 'DEBUG' if args.verbose else 'INFO'
    logger = setup_logging(level=log_level)
    
    # Validate query
    is_valid, error_msg = validate_query(args.query)
    if not is_valid:
        logger.error(f"Invalid query: {error_msg}")
        sys.exit(1)
    
    logger.info(f"Starting scrape from {args.source} with query: '{args.query}'")
    logger.info(f"Limit: {args.limit}, Output: {args.output}.{args.format}")
    
    try:
        # Get scraper instance
        scraper = get_scraper(args.source, headless=not args.no_headless)
        
        # Perform scraping
        results = scraper.scrape(args.query, limit=args.limit)
        
        if not results:
            logger.warning("No results found")
            sys.exit(0)
        
        logger.info(f"Successfully scraped {len(results)} businesses")
        
        # Export results
        exporter = Exporter()
        
        if args.format == 'all':
            files = exporter.export_multiple_formats(results, args.output)
            logger.info(f"Results exported to: {', '.join(files)}")
        else:
            filename = f"{args.output}.{args.format}"
            exporter.export(results, filename, args.format)
            logger.info(f"Results exported to: {filename}")
        
        # Print summary
        print(f"\n{'='*60}")
        print(f"Scraping Complete!")
        print(f"{'='*60}")
        print(f"Source: {scraper.get_source_name()}")
        print(f"Query: {args.query}")
        print(f"Results: {len(results)} businesses")
        print(f"Output: {filename if args.format != 'all' else 'multiple formats'}")
        print(f"{'='*60}\n")
        
    except KeyboardInterrupt:
        logger.info("Scraping interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error during scraping: {str(e)}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
