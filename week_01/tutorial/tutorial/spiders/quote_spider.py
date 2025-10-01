from pathlib import Path
import scrapy

class QuoteSpider_01(scrapy.Spider):
    name = 'quotes_01'
    
    async def start(self):
        urls= [
            "https://quotes.toscrape.com/page/1/",
            "https://quotes.toscrape.com/page/2/",
        ]
        
        for url in urls:
            yield scrapy.Request(url=url, callback=self.parse)
        
    def parse(self, response):
        page = response.url.split('/')[-2]
        filename = f'quotes-{page}.html'
        Path(filename).write_bytes(response.body)
        self.log(f'Saved file {filename}')

class QuoteSpider(scrapy.Spider):
    name = 'quotes'
    
    start_urls = [
        "https://quotes.toscrape.com/page/1/",
    ]
        
    def parse(self, response):
        for quote in response.css('div.quote'):
            yield {
                'text' : quote.css('span.text::text').get(),
                'author' : quote.css('span small.author::text').get(),
                'tags' : quote.css('div.tags a.tag::text').getall()
            }
        if response.css('li.next a::attr(href)').get():
            
            # basic
            # next_page = response.urljoin(response.css('li.next a::attr(href)').get())
            # yield scrapy.Request(next_page, callback=self.parse)
            
            # shortcut
            next_page = response.css('li.next a::attr(href)').get()
            yield response.follow(next_page, callback=self.parse)
            
            
            # other 
            next_pages = response.css('li.next a::attr(href)')
            for next_page in next_pages:
                yield response.follow(next_page, callback=self.parse)

class AuthorSpider(scrapy.Spider):
    name = 'author'
    
    start_urls = [
        'https://quotes.toscrape.com/',
    ]
    
    def parse(self, response):
        author_page_links = response.css('.author + a')
        yield from response.follow_all(author_page_links, callback=self.parse_author)
        
        pagination_links = response.css('li.next a')
        yield from response.follow_all(pagination_links, callback=self.parse)
    
    def parse_author(self, response):
        author = response.css('div.author-details')
        yield {
            'name' : author.css('h3.author-title::text').get(),
            'birth_date' : author.css('span.author-born-date::text').get(),
            'birth_location' : author.css('span.author-born-location::text').get(),
            'description' : author.css('div.author-description::text').get(),
        }

class TagSpider(scrapy.Spider):
    name = 'tag'
    
    async def start(self):
        tag = getattr(self, 'tag', None)
        url = f'https://quotes.toscrape.com/'
        if tag is not None:
            url = f'{url}/tag/{tag}'
        yield scrapy.Request(url, callback=self.parse)
    
    def parse(self, response):
        for quote in response.css('div.quote'):
            yield {
                'text' : quote.css('span.text::text').get(),
                'author' : quote.css('span small.author::text').get(),
            }
        
        next_pages = response.css('li.next a')
        yield from response.follow_all(next_pages, callback=self.parse)