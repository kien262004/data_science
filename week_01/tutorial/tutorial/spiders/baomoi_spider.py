import scrapy
import os

class BaomoiSpider(scrapy.Spider):
    name = "baomoi"
    start_urls = ['https://baomoi.com']

    def parse(self, response):
        # Extract links to individual artwork pages
        elements = response.css('div.list a')
        for element in elements:
            yield from self.parse_element(element)

    def parse_element(self, element):
        # Extract artwork title and image URL
        title = element.css('a::attr(title)').get()
        image_url = element.css('img::attr(src)').get()

        if image_url:
            yield {
                'title': title,
                'image_url': image_url
            }
            if not image_url.endswith('.jpg'):
                return
            # Download the image
            yield scrapy.Request(image_url, callback=self.save_image, meta={'title': title})

    def save_image(self, response):
        title = response.meta['title']
        image_data = response.body
        filename = f"{title}.jpg"
        filepath = os.path.join('images', filename)

        os.makedirs('images', exist_ok=True)
        with open(filepath, 'wb') as f:
            f.write(image_data)
        self.log(f'Saved image {filepath}')