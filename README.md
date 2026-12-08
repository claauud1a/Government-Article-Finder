# Government Article Finder

## About the Project

This project was created to make researching government articles easier and less time-consuming. Instead of manually searching through hundreds of articles, users can search for specific keywords and automatically collect relevant articles from the Federal Trade Commission (FTC) website.

The program organizes the results into Excel spreadsheets and saves individual articles as text files for further research.

I also developed a web interface to make the search process more user-friendly.

## User Interface

The user interface was designed to make searching for government articles simple.

Users can enter a keyword, select a government website, and
choose how many pages to search.

![Article Finder Interface](screenshots/article-finder.png)


## Features

- Search FTC articles using custom keywords.
- Choose how many pages to search.
- Collect article titles, dates, links, and content.
- Filter articles based on keywords.
- Export search results to Excel and CSV files.
- Save individual articles as text files.
- Provide a simple web-based search interface.

## Technologies Used

- **Frontend:** React, JavaScript, HTML, CSS
- **Web Scraping:** Python, BeautifulSoup, Requests, lxml
- **Data Processing:** Pandas
- **File Generation:** Openpyxl, XlsxWriter

## How to Run the Project

### Install Python Dependencies

```bash
py -3.13 -m pip install -r requirements.txt
```

### Run the Web Scraper

```bash
py -3.13 web_scrapper.py --keyword "CEO" --pages 5 --save-txt
```

Users can replace "CEO" with any keyword they want to research.

### Run the Frontend

```bash
cd frontend/gov-ui
npm install
npm run dev
```

Open http://localhost:5173/ in your browser.

## Example Search Topics

- Multi-Level Marketing
- Pyramid Schemes
- Network Marketing
- Federal Trade Commission
- FTC Regulations

## Future Improvements

- Connect the frontend directly to the Python scraper.
- Display real search results on the website.
- Allow users to download Excel files directly from the website.
- Support additional government websites.
