# Python Web Application with HTTP and UDP Socket Servers

## Description

This project is a simple Python web application created as part of Python Web Module 4 homework.

The application runs an HTTP server and a UDP socket server in separate threads.  
The HTTP server handles web pages, static files, routing, form submission, and 404 errors.  
The UDP socket server receives form data from the web application and saves it into a JSON file.

## Features

- HTTP server running on port `3000`
- UDP socket server running on port `5000`
- Routing for:
  - `/` - home page
  - `/message` - message form page
- Static file handling:
  - `style.css`
  - `logo.png`
- Form processing from `message.html`
- Sending form data from HTTP server to UDP socket server
- Saving received messages to `storage/data.json`
- Timestamp-based message storage
- Custom 404 error page
- HTTP and socket servers running in separate threads

## Project Structure

```text
.
├── main.py
├── index.html
├── message.html
├── error.html
├── style.css
├── logo.png
└── storage
    └── data.json