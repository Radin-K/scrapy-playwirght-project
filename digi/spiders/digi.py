import scrapy
from scrapy.http import HtmlResponse
from scrapy_playwright.page import PageMethod
from digi.items import DigiItem


class DigiSpider(scrapy.Spider):
    name = 'digi'
    async def start(self):
        yield scrapy.Request("https://www.digikala.com/search/category-notebook-netbook-ultrabook/apple/?sort=7&camCode=2174", meta={
            'playwright': True, "playwright_include_page": True
        }, callback=self.parse)



    async def parse(self, response):
        page = response.meta['playwright_page']
        await page.wait_for_timeout(4000)

        try:
            await page.click("text='فعلا نه'")
        except:
            pass
        for _ in range(1):  # adjust number of scrolls
            await page.mouse.wheel(0, 1000)
            await page.wait_for_timeout(200)
        html = await page.content()

        rendered_res = HtmlResponse(url=response.url, body=html, encoding='utf-8', request=response.request)
        cards = rendered_res.xpath(
            "//div[contains(@class,'product-list_ProductList__item')]"
        )
        for card in cards:
            link = card.xpath(".//a[contains(@href,'/product')]/@href").get()
            if link is not None:
                link = response.urljoin(link)
                yield scrapy.Request(link, meta={'playwright': True, "playwright_page_methods": [
                    PageMethod("wait_for_load_state", "networkidle")
                    ]}, callback=self.parse_item)

        await page.close()


    async def parse_item(self, response):
        print(response.text)
        #page = response.meta['playwright_page']
        #for _ in range(4):  # adjust number of scrolls
            #await page.mouse.wheel(0, 1000)
            #await page.wait_for_timeout(100)
        #html = await page.content()
        #renderd_res = HtmlResponse(url=response.url, body=html, encoding='utf-8', request=response.request)

        item = DigiItem()

        item['name'] = response.xpath("//h1[contains(@data-testid, 'pdp-title')]/text()").get()
        item['price'] = response.xpath("//span[contains(@data-testid, 'price-no-discount')]/text()").get()
        item['guarantee'] = response.xpath("//div[@class='flex w-full']/p/text()").get()
        item_properties = response.xpath("//ul[contains(@class, '!pb-0 flex gap-1 w-max lg:w-auto lg:gap-2 mt-2 lg:mt-0 lg:grid lg:grid-cols-3 lg:overflow-hidden')]/li")
        item['properties'] = {}
        for p in item_properties:
            proper = p.xpath(".//p/text()").getall()
            item['properties'][proper[0]] = proper[1]

        item['rating'] = response.xpath("//div[contains(@class, 'w-full flex items-center flex-wrap')]/div[contains(@class, 'flex items-center')]/div[contains(@aria-hidden, 'false')]/following-sibling::p[1]/text()").get()
        item['url'] = response.url
        yield item

