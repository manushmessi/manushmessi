from duckduckgo_search import DDGS
import json

def test():
    try:
        print("Searching DDGS Shopping...")
        with DDGS() as ddgs:
            results = list(ddgs.shopping('iPhone 15', region='in-en', max_results=30))
            print(f'Found {len(results)} raw results')
            
            amazon_count = 0
            flipkart_count = 0
            
            for r in results:
                source = r.get("source", "").lower()
                url = r.get("url", "").lower()
                print(f'- [{source}] {r.get("title")[:30]}... ({url[:40]}...)')
                
                if 'amazon' in source or 'amazon' in url:
                    amazon_count += 1
                if 'flipkart' in source or 'flipkart' in url:
                    flipkart_count += 1
            
            print(f"\nAmazon found: {amazon_count}")
            print(f"Flipkart found: {flipkart_count}")
            
    except Exception as e:
        print(f'Error: {e}')

if __name__ == "__main__":
    test()
