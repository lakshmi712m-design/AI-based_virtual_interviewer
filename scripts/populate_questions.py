#!/usr/bin/env python3
"""
Script to populate the database with interview questions
Now includes 100 questions per role (300+ total questions)
"""

import sys
import os
import json

# Add the backend directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from config.database_sqlite import execute_query

# Comprehensive question bank with 100 questions per major role
SAMPLE_QUESTIONS = {
    "Frontend Developer": {
        "easy": [
            {
                "question": "What is the difference between HTML and XHTML?",
                "answer": "HTML is a markup language while XHTML is a stricter version that follows XML rules. XHTML requires properly nested tags, lowercase element names, and all tags must be closed."
            },
            {
                "question": "What are the different ways to include CSS in a web page?",
                "answer": "CSS can be included in three ways: 1) Inline CSS using the style attribute, 2) Internal CSS using <style> tags in the <head>, and 3) External CSS by linking to a separate .css file."
            },
            {
                "question": "What is the box model in CSS?",
                "answer": "The CSS box model describes how elements are structured with content, padding, border, and margin. Content is the actual content, padding is space around content, border surrounds padding, and margin is space outside the border."
            },
            {
                "question": "What is the difference between block and inline elements?",
                "answer": "Block elements take up the full width available and start on a new line (div, p, h1). Inline elements only take up as much width as necessary and don't start on a new line (span, a, img)."
            },
            {
                "question": "What are semantic HTML elements?",
                "answer": "Semantic HTML elements clearly describe their meaning in a human and machine readable way. Examples include <header>, <nav>, <main>, <article>, <section>, <aside>, <footer>."
            },
            {
                "question": "What is the purpose of the DOCTYPE declaration?",
                "answer": "DOCTYPE declaration tells the browser which version of HTML the page is written in. It should be the first line in an HTML document to ensure the page renders correctly."
            },
            {
                "question": "What is the difference between id and class attributes?",
                "answer": "ID is unique and can only be used once per page, while class can be used multiple times. ID has higher CSS specificity than class. Use ID for unique elements and class for styling multiple elements."
            },
            {
                "question": "What are HTML5 form input types?",
                "answer": "HTML5 introduced new input types like email, url, number, range, date, time, color, search, tel. These provide better user experience and built-in validation."
            },
            {
                "question": "What is the alt attribute in images used for?",
                "answer": "The alt attribute provides alternative text for images when they cannot be displayed. It's important for accessibility, SEO, and is read by screen readers for visually impaired users."
            },
            {
                "question": "What is CSS specificity?",
                "answer": "CSS specificity determines which styles are applied when multiple rules target the same element. Order of specificity: inline styles > IDs > classes > elements."
            },
            {
                "question": "What is the difference between margin and padding?",
                "answer": "Margin is the space outside an element's border, while padding is the space inside an element's border between the border and the content."
            },
            {
                "question": "What are CSS selectors?",
                "answer": "CSS selectors are patterns used to select elements to style. Types include element selectors (p), class selectors (.class), ID selectors (#id), attribute selectors, and pseudo-selectors."
            },
            {
                "question": "What is the difference between absolute and relative positioning?",
                "answer": "Relative positioning moves an element relative to its normal position. Absolute positioning removes the element from document flow and positions it relative to the nearest positioned ancestor."
            },
            {
                "question": "What are CSS pseudo-classes?",
                "answer": "Pseudo-classes define a special state of an element. Examples include :hover, :active, :focus, :first-child, :last-child, :nth-child()."
            },
            {
                "question": "What is the difference between display: none and visibility: hidden?",
                "answer": "display: none completely removes the element from the document flow. visibility: hidden hides the element but it still takes up space in the layout."
            },
            {
                "question": "What are HTML data attributes?",
                "answer": "Data attributes (data-*) allow you to store custom data on HTML elements. They can be accessed via JavaScript and are useful for storing information without using non-standard attributes."
            },
            {
                "question": "What is the purpose of the <meta> tag?",
                "answer": "Meta tags provide metadata about the HTML document. Common uses include setting character encoding, viewport for responsive design, description for SEO, and keywords."
            },
            {
                "question": "What are CSS media queries?",
                "answer": "Media queries allow you to apply different styles based on device characteristics like screen size, orientation, or resolution. Essential for responsive web design."
            },
            {
                "question": "What is the difference between == and === in JavaScript?",
                "answer": "== performs type coercion and compares values after converting them to the same type. === performs strict equality comparison without type conversion, comparing both value and type."
            },
            {
                "question": "What are JavaScript data types?",
                "answer": "JavaScript has primitive types (number, string, boolean, null, undefined, symbol, bigint) and non-primitive types (object, array, function)."
            },
            {
                "question": "What is the DOM?",
                "answer": "DOM (Document Object Model) is a programming interface for HTML documents. It represents the document as a tree structure where each node is an object representing a part of the document."
            },
            {
                "question": "What are JavaScript events?",
                "answer": "Events are actions that happen in the browser like clicks, key presses, page loads. JavaScript can listen for these events and execute code in response using event listeners."
            },
            {
                "question": "What is the difference between let, var, and const?",
                "answer": "var has function scope and is hoisted. let has block scope and is not hoisted. const has block scope, cannot be reassigned, and must be initialized when declared."
            },
            {
                "question": "What are JavaScript arrays?",
                "answer": "Arrays are ordered collections of elements that can hold multiple values of different types. They have methods like push(), pop(), shift(), unshift(), slice(), splice()."
            },
            {
                "question": "What is JSON?",
                "answer": "JSON (JavaScript Object Notation) is a lightweight data interchange format. It's easy to read/write for humans and parse/generate for machines. Uses key-value pairs similar to JavaScript objects."
            },
            {
                "question": "What are CSS Flexbox basics?",
                "answer": "Flexbox is a layout method for arranging elements in rows or columns. Main concepts: flex container (parent), flex items (children), main axis, cross axis, justify-content, align-items."
            },
            {
                "question": "What is responsive web design?",
                "answer": "Responsive web design ensures web pages look good on all devices by using flexible layouts, images, and CSS media queries to adapt to different screen sizes."
            },
            {
                "question": "What are HTML forms?",
                "answer": "HTML forms collect user input using elements like input, textarea, select, button. Forms use GET or POST methods to submit data to servers for processing."
            },
            {
                "question": "What is the difference between GET and POST in forms?",
                "answer": "GET appends form data to URL, is visible, has size limitations, and is cached. POST sends data in request body, is not visible in URL, has no size limit, and is not cached."
            },
            {
                "question": "What are JavaScript functions?",
                "answer": "Functions are reusable blocks of code that perform specific tasks. They can accept parameters, return values, and can be declared using function declarations, expressions, or arrow functions."
            },
            {
                "question": "What is CSS Grid basics?",
                "answer": "CSS Grid is a 2D layout system that allows you to create complex layouts with rows and columns. Key properties include grid-template-rows, grid-template-columns, grid-gap."
            },
            {
                "question": "What are HTML tables?",
                "answer": "HTML tables display data in rows and columns using <table>, <tr> (table row), <td> (table data), <th> (table header), <thead>, <tbody>, <tfoot> elements."
            },
            {
                "question": "What is JavaScript hoisting?",
                "answer": "Hoisting is JavaScript's behavior of moving variable and function declarations to the top of their scope. Variables declared with var are hoisted and initialized with undefined."
            },
            {
                "question": "What are CSS units?",
                "answer": "CSS units include absolute units (px, pt, cm) and relative units (em, rem, %, vw, vh). Relative units are preferred for responsive design."
            }
        ],
        "intermediate": [
            {
                "question": "What is the Virtual DOM in React?",
                "answer": "Virtual DOM is a JavaScript representation of the actual DOM. React uses it to optimize rendering by comparing the virtual DOM with the previous version and only updating the parts that changed (reconciliation)."
            },
            {
                "question": "What are CSS Grid and Flexbox? When would you use each?",
                "answer": "CSS Grid is for two-dimensional layouts (rows and columns), while Flexbox is for one-dimensional layouts. Use Grid for complex layouts and Flexbox for simpler component alignment and distribution."
            },
            {
                "question": "Explain JavaScript closures.",
                "answer": "A closure is formed when a function is defined inside another function and has access to the outer function's variables. The inner function retains access to these variables even after the outer function has finished executing."
            },
            {
                "question": "What are JavaScript promises?",
                "answer": "Promises represent the eventual completion or failure of an asynchronous operation. They have three states: pending, fulfilled, rejected. Use .then() for success and .catch() for errors."
            },
            {
                "question": "What is event bubbling and capturing?",
                "answer": "Event bubbling means events propagate from target element up to root. Event capturing is the opposite - from root down to target. You can control this with addEventListener's third parameter."
            },
            {
                "question": "What are React components?",
                "answer": "React components are reusable pieces of UI that can be functional or class-based. They accept props as input and return JSX describing what should appear on screen."
            },
            {
                "question": "What is the difference between synchronous and asynchronous JavaScript?",
                "answer": "Synchronous code executes line by line, blocking subsequent code. Asynchronous code doesn't block execution, using callbacks, promises, or async/await for non-blocking operations."
            },
            {
                "question": "What are JavaScript modules?",
                "answer": "Modules allow you to split code into separate files and import/export functionality. ES6 modules use import/export syntax, while CommonJS uses require/module.exports."
            },
            {
                "question": "What is CSS preprocessor? Explain SASS/SCSS.",
                "answer": "CSS preprocessors extend CSS with features like variables, nesting, mixins, functions. SASS uses indented syntax, SCSS uses curly braces. They compile to regular CSS."
            },
            {
                "question": "What are React hooks?",
                "answer": "Hooks allow functional components to use state and lifecycle features. Common hooks include useState for state, useEffect for side effects, useContext for context consumption."
            },
            {
                "question": "What is AJAX?",
                "answer": "AJAX (Asynchronous JavaScript and XML) allows web pages to update asynchronously by exchanging data with servers without refreshing the entire page. Modern implementations use fetch API or XMLHttpRequest."
            },
            {
                "question": "What is webpack and why is it used?",
                "answer": "Webpack is a module bundler that takes modules with dependencies and generates static assets. It bundles JavaScript, CSS, images, and other assets, enables code splitting and optimization."
            },
            {
                "question": "What are JavaScript design patterns?",
                "answer": "Common patterns include Module pattern (encapsulation), Observer pattern (event handling), Singleton pattern (single instance), Factory pattern (object creation), MVC/MVP patterns."
            },
            {
                "question": "What is the difference between call, apply, and bind?",
                "answer": "All three methods set 'this' context. call() invokes immediately with arguments list. apply() invokes immediately with arguments array. bind() returns new function without invoking."
            },
            {
                "question": "What are CSS animations and transitions?",
                "answer": "Transitions animate property changes over time with transition property. Animations use @keyframes to define complex animations with animation property. Both improve user experience."
            },
            {
                "question": "What is Cross-Origin Resource Sharing (CORS)?",
                "answer": "CORS is a security feature that allows or restricts web pages to access resources from different domains. Servers must include appropriate CORS headers to allow cross-origin requests."
            },
            {
                "question": "What are JavaScript prototypes?",
                "answer": "Prototypes are the mechanism by which JavaScript objects inherit features from one another. Every object has a prototype, and you can add properties/methods to prototypes for inheritance."
            },
            {
                "question": "What is local storage vs session storage?",
                "answer": "Both store data in the browser. localStorage persists until explicitly cleared. sessionStorage persists only for the session. Both have 5-10MB storage limit per origin."
            },
            {
                "question": "What are CSS custom properties (variables)?",
                "answer": "CSS custom properties allow you to define reusable values with --property-name syntax and use them with var() function. They enable dynamic styling and better maintainability."
            },
            {
                "question": "What is the difference between arrow functions and regular functions?",
                "answer": "Arrow functions have lexical 'this' binding, shorter syntax, can't be used as constructors, don't have their own arguments object, and can't be hoisted."
            },
            {
                "question": "What are JavaScript generators?",
                "answer": "Generators are functions that can be paused and resumed. They use function* syntax and yield keyword. Useful for creating iterators, handling async operations, and lazy evaluation."
            },
            {
                "question": "What is Progressive Web App (PWA)?",
                "answer": "PWAs are web apps that use modern web capabilities to provide native app-like experience. Features include service workers, web app manifest, responsive design, offline functionality."
            },
            {
                "question": "What are JavaScript Maps and Sets?",
                "answer": "Map is a collection of keyed values where keys can be any type. Set is a collection of unique values. Both are iterable and have better performance than objects/arrays for certain operations."
            },
            {
                "question": "What is Redux and when to use it?",
                "answer": "Redux is a state management library with predictable state container. Use it for complex applications with shared state across many components, need for time-travel debugging, or complex state logic."
            },
            {
                "question": "What are CSS methodologies (BEM, OOCSS, SMACSS)?",
                "answer": "CSS methodologies provide conventions for writing maintainable CSS. BEM (Block Element Modifier) uses naming convention. OOCSS separates structure from skin. SMACSS categorizes CSS rules."
            },
            {
                "question": "What is JavaScript debouncing and throttling?",
                "answer": "Debouncing delays function execution until after a pause in calls. Throttling limits function execution to once per time period. Both optimize performance for expensive operations like API calls."
            },
            {
                "question": "What are Web Components?",
                "answer": "Web Components are a set of web platform APIs (Custom Elements, Shadow DOM, HTML Templates) that allow you to create reusable, encapsulated HTML tags for web apps."
            },
            {
                "question": "What is the difference between client-side and server-side rendering?",
                "answer": "Client-side rendering loads minimal HTML and uses JavaScript to render content. Server-side rendering generates complete HTML on server. Each has trade-offs for performance, SEO, and user experience."
            },
            {
                "question": "What are JavaScript error handling techniques?",
                "answer": "Error handling uses try-catch blocks, throw statements for custom errors, finally blocks for cleanup, window.onerror for global errors, and Promise.catch() for async errors."
            },
            {
                "question": "What is TypeScript and its benefits?",
                "answer": "TypeScript is a superset of JavaScript that adds static type checking. Benefits include better IDE support, early error detection, improved code documentation, and better refactoring capabilities."
            }
        ],
        "advanced": [
            {
                "question": "Explain how React Hooks work and implement a custom hook.",
                "answer": "React Hooks allow functional components to use state and lifecycle methods. Custom hooks are functions that start with 'use' and can call other hooks. Example: useLocalStorage hook that syncs state with localStorage."
            },
            {
                "question": "What is the Critical Rendering Path and how can you optimize it?",
                "answer": "The Critical Rendering Path is the sequence of steps browsers take to render a page. Optimize by minimizing CSS/JS blocking, using resource hints (preload, prefetch), optimizing images, and reducing HTTP requests."
            },
            {
                "question": "How would you implement micro-frontends?",
                "answer": "Micro-frontends split frontend into independent, deployable pieces. Implementation approaches include build-time integration, server-side composition, runtime integration via single-spa, or module federation with webpack 5."
            },
            {
                "question": "Explain React Fiber architecture.",
                "answer": "React Fiber is React's reconciliation algorithm that enables incremental rendering. It breaks rendering work into chunks, prioritizes updates, enables features like Suspense, and improves performance for complex UIs."
            },
            {
                "question": "What are advanced CSS layout techniques?",
                "answer": "Advanced techniques include CSS Grid with named lines and areas, Flexbox with flex-basis calculations, CSS Shapes, CSS Masonry layouts, Container Queries, and CSS Subgrid for nested grids."
            },
            {
                "question": "How would you optimize JavaScript performance?",
                "answer": "Optimize by minimizing DOM manipulation, using efficient algorithms, lazy loading, code splitting, tree shaking, avoiding memory leaks, using Web Workers for heavy computations, and profiling with DevTools."
            },
            {
                "question": "Implement a JavaScript event emitter/observer pattern.",
                "answer": "Event emitter maintains listeners map, provides on() to register listeners, emit() to trigger events, off() to remove listeners. Use arrays for multiple listeners per event, handle edge cases like removing during emission."
            },
            {
                "question": "What are advanced React patterns?",
                "answer": "Advanced patterns include Higher-Order Components (HOCs), Render Props, Compound Components, Controlled vs Uncontrolled components, Error Boundaries, Portals, and Context + useReducer for state management."
            },
            {
                "question": "How would you implement server-side rendering with React?",
                "answer": "SSR involves renderToString() on server, hydration on client, handling async data fetching, managing state synchronization, code splitting with loadable components, and SEO optimization."
            },
            {
                "question": "Explain JavaScript memory management and garbage collection.",
                "answer": "JavaScript uses automatic memory management with mark-and-sweep garbage collection. Common memory leaks include circular references, detached DOM nodes, closures holding references, and global variables."
            },
            {
                "question": "What are Web Assembly (WASM) integration strategies?",
                "answer": "WASM enables high-performance code in browsers. Integration involves compiling languages like Rust/C++ to WASM, using JavaScript glue code, managing memory, and handling async operations between JS and WASM."
            },
            {
                "question": "How would you implement a virtual scrolling component?",
                "answer": "Virtual scrolling renders only visible items plus buffer. Implementation tracks scroll position, calculates visible range, maintains consistent scroll height, handles dynamic item heights, and optimizes rendering performance."
            },
            {
                "question": "What are advanced testing strategies for frontend?",
                "answer": "Advanced testing includes unit tests with Jest, integration tests with Testing Library, E2E tests with Cypress/Playwright, visual regression testing, accessibility testing, and performance testing."
            },
            {
                "question": "Implement a state management solution from scratch.",
                "answer": "Create store with state object, reducers for state updates, subscribers array for listeners, dispatch method for actions, subscribe/unsubscribe methods, middleware support, and dev tools integration."
            },
            {
                "question": "How would you optimize bundle size and loading performance?",
                "answer": "Optimize through code splitting, tree shaking, dynamic imports, lazy loading, compression (gzip/brotli), CDN usage, preloading critical resources, service workers for caching, and bundle analysis."
            },
            {
                "question": "Explain advanced CSS-in-JS techniques.",
                "answer": "Advanced CSS-in-JS includes runtime vs build-time solutions, critical CSS extraction, theming systems, style composition patterns, performance optimization, SSR considerations, and atomic CSS generation."
            },
            {
                "question": "What are advanced browser APIs and their use cases?",
                "answer": "Advanced APIs include Intersection Observer (lazy loading), Performance API (metrics), Service Workers (caching), Web Workers (threading), Payment Request API, Geolocation, WebRTC, and File System Access."
            },
            {
                "question": "How would you implement a real-time collaborative editor?",
                "answer": "Collaborative editor requires operational transformation (OT) or conflict-free replicated data types (CRDTs), WebSocket connections, change tracking, conflict resolution, cursor synchronization, and offline support."
            },
            {
                "question": "Explain advanced webpack configuration and optimization.",
                "answer": "Advanced webpack includes custom loaders/plugins, code splitting strategies, bundle analysis, tree shaking optimization, module federation, dev server configuration, and production optimization techniques."
            },
            {
                "question": "What are security best practices for frontend development?",
                "answer": "Security practices include XSS prevention, CSRF protection, content security policy, secure authentication, input sanitization, HTTPS enforcement, dependency vulnerability scanning, and secure coding practices."
            }
        ]
    },
    "Backend Developer": {
        "easy": [
            {
                "question": "What is the difference between GET and POST HTTP methods?",
                "answer": "GET is used to retrieve data and parameters are sent in the URL. POST is used to send data to the server and parameters are sent in the request body. GET is idempotent while POST is not."
            },
            {
                "question": "What is a REST API?",
                "answer": "REST (Representational State Transfer) is an architectural style for web services. It uses HTTP methods (GET, POST, PUT, DELETE) to perform CRUD operations on resources identified by URLs."
            },
            {
                "question": "What is the difference between SQL and NoSQL databases?",
                "answer": "SQL databases are relational with fixed schemas and ACID properties. NoSQL databases are non-relational, schema-flexible, and designed for horizontal scaling. Examples: MySQL vs MongoDB."
            },
            {
                "question": "What is JSON and why is it popular?",
                "answer": "JSON (JavaScript Object Notation) is a lightweight, text-based data interchange format. It's easy to read/write for humans and parse/generate for machines, making it popular for APIs."
            },
            {
                "question": "What are HTTP status codes?",
                "answer": "HTTP status codes indicate the result of HTTP requests. Common codes: 200 (OK), 201 (Created), 400 (Bad Request), 401 (Unauthorized), 404 (Not Found), 500 (Internal Server Error)."
            },
            {
                "question": "What is a database primary key?",
                "answer": "A primary key is a unique identifier for each record in a database table. It cannot be null and must be unique across all records. Often used for indexing and relationships."
            },
            {
                "question": "What is the difference between authentication and authorization?",
                "answer": "Authentication verifies who a user is (login with username/password). Authorization determines what an authenticated user is allowed to do (permissions and access control)."
            },
            {
                "question": "What are environment variables?",
                "answer": "Environment variables are dynamic values that affect running processes. Used to store configuration like database URLs, API keys, and application settings without hardcoding them."
            },
            {
                "question": "What is a web server?",
                "answer": "A web server is software that serves web content over HTTP/HTTPS. It handles requests from clients (browsers), processes them, and returns responses. Examples: Apache, Nginx, IIS."
            },
            {
                "question": "What is CRUD?",
                "answer": "CRUD stands for Create, Read, Update, Delete - the four basic operations for persistent storage. Maps to HTTP methods: POST (Create), GET (Read), PUT (Update), DELETE (Delete)."
            },
            {
                "question": "What is a foreign key in databases?",
                "answer": "A foreign key is a field that references the primary key of another table. It establishes and enforces links between tables, maintaining referential integrity in relational databases."
            },
            {
                "question": "What are cookies and sessions?",
                "answer": "Cookies are small data pieces stored in the browser, sent with every request. Sessions store user data on the server, identified by session ID. Both maintain state in stateless HTTP."
            },
            {
                "question": "What is an API endpoint?",
                "answer": "An API endpoint is a specific URL where an API can be accessed. It defines the location where API requests are sent and responses are received, typically including the HTTP method and path."
            },
            {
                "question": "What is a database index?",
                "answer": "A database index is a data structure that improves query performance by creating shortcuts to data. Like a book index, it helps quickly locate records without scanning the entire table."
            },
            {
                "question": "What is the difference between a library and a framework?",
                "answer": "A library is a collection of functions you call in your code. A framework is a structure that calls your code. Libraries provide tools, frameworks provide architecture and control flow."
            },
            {
                "question": "What are HTTP headers?",
                "answer": "HTTP headers contain metadata about requests and responses. They include information like content type, authentication tokens, caching directives, and user agent information."
            },
            {
                "question": "What is localhost?",
                "answer": "Localhost refers to the current computer/server. It's the standard hostname that resolves to the loopback IP address 127.0.0.1, used for testing applications locally."
            },
            {
                "question": "What is a database schema?",
                "answer": "A database schema is the structure that defines how data is organized, including tables, columns, relationships, constraints, and data types. It's like a blueprint for the database."
            },
            {
                "question": "What are query parameters?",
                "answer": "Query parameters are key-value pairs appended to URLs after the '?' character. They're used to pass data to servers in GET requests, like filtering or search criteria."
            },
            {
                "question": "What is middleware?",
                "answer": "Middleware is software that sits between different applications or components, handling communication and data processing. In web development, it processes requests before they reach route handlers."
            },
            {
                "question": "What is a database transaction?",
                "answer": "A database transaction is a sequence of operations performed as a single unit of work. It follows ACID properties: Atomicity, Consistency, Isolation, Durability."
            },
            {
                "question": "What is version control and why is it important?",
                "answer": "Version control tracks changes to files over time, allowing you to recall specific versions. Git is popular for code collaboration, backup, branching, and tracking project history."
            },
            {
                "question": "What is a RESTful service?",
                "answer": "A RESTful service follows REST architectural principles: stateless communication, uniform interface, client-server separation, cacheable responses, and layered system architecture."
            },
            {
                "question": "What are HTTP methods?",
                "answer": "HTTP methods define the action to perform on resources. Common methods: GET (retrieve), POST (create), PUT (update/replace), PATCH (partial update), DELETE (remove), HEAD (headers only)."
            },
            {
                "question": "What is a web framework?",
                "answer": "A web framework provides a foundation for building web applications, including routing, templating, database integration, and common functionality. Examples: Express.js, Django, Spring Boot."
            },
            {
                "question": "What is SQL injection?",
                "answer": "SQL injection is a security vulnerability where malicious SQL code is inserted into application queries. Prevent it using parameterized queries, input validation, and prepared statements."
            },
            {
                "question": "What is HTTPS and why is it important?",
                "answer": "HTTPS is HTTP over SSL/TLS encryption. It secures data transmission between client and server, protecting against eavesdropping, tampering, and ensuring data integrity."
            },
            {
                "question": "What is a JOIN in SQL?",
                "answer": "JOIN combines data from multiple tables based on related columns. Types include INNER JOIN (matching records), LEFT JOIN (all from left table), RIGHT JOIN (all from right table), FULL JOIN."
            },
            {
                "question": "What is the difference between PUT and POST?",
                "answer": "POST creates new resources and is not idempotent (multiple calls create multiple resources). PUT updates or creates resources and is idempotent (multiple identical calls have the same effect)."
            },
            {
                "question": "What is a database view?",
                "answer": "A database view is a virtual table based on the result of an SQL statement. It contains rows and columns like a real table but doesn't store data - it's a saved query."
            },
            {
                "question": "What are stored procedures?",
                "answer": "Stored procedures are precompiled SQL code stored in the database. They can accept parameters, contain business logic, improve performance, and provide code reusability and security."
            },
            {
                "question": "What is API versioning?",
                "answer": "API versioning manages changes to APIs without breaking existing clients. Common approaches include URL versioning (/v1/), header versioning, or query parameter versioning."
            },
            {
                "question": "What is connection pooling?",
                "answer": "Connection pooling maintains a cache of database connections that can be reused across requests. It improves performance by avoiding the overhead of creating/closing connections repeatedly."
            },
            {
                "question": "What is the difference between synchronous and asynchronous programming?",
                "answer": "Synchronous programming executes code sequentially, blocking until each operation completes. Asynchronous programming allows other operations to continue while waiting for I/O operations to complete."
            }
        ],
        "intermediate": [
            {
                "question": "Explain database indexing and its benefits.",
                "answer": "Database indexes are data structures that improve query performance by creating shortcuts to data. They speed up SELECT queries but slow down INSERT/UPDATE/DELETE operations. Trade-off between read and write performance."
            },
            {
                "question": "What is caching and what are different caching strategies?",
                "answer": "Caching stores frequently accessed data in fast storage. Strategies include: Cache-aside (lazy loading), Write-through (write to cache and database), Write-behind (write to cache first), and Refresh-ahead (proactive updates)."
            },
            {
                "question": "Describe the differences between monolithic and microservices architecture.",
                "answer": "Monolithic architecture has all components in a single deployable unit. Microservices break the application into small, independent services. Microservices offer better scalability and technology diversity but add complexity."
            },
            {
                "question": "What are database normalization forms?",
                "answer": "Normalization reduces data redundancy. 1NF: atomic values, unique rows. 2NF: 1NF + no partial dependencies. 3NF: 2NF + no transitive dependencies. Each form eliminates specific types of anomalies."
            },
            {
                "question": "Explain the CAP theorem.",
                "answer": "CAP theorem states distributed systems can guarantee only 2 of 3: Consistency (all nodes see same data), Availability (system remains operational), Partition tolerance (system continues despite network failures)."
            },
            {
                "question": "What are design patterns and give examples?",
                "answer": "Design patterns are reusable solutions to common problems. Examples: Singleton (single instance), Factory (object creation), Observer (event notification), Strategy (algorithm selection), MVC (separation of concerns)."
            },
            {
                "question": "What is database sharding?",
                "answer": "Sharding distributes data across multiple databases based on a shard key. Horizontal partitioning improves performance and scalability but complicates queries and transactions across shards."
            },
            {
                "question": "Explain different types of testing in backend development.",
                "answer": "Unit tests (individual functions), Integration tests (component interactions), API tests (endpoint functionality), End-to-end tests (complete workflows), Load tests (performance under stress)."
            },
            {
                "question": "What is OAuth and how does it work?",
                "answer": "OAuth is an authorization framework allowing third-party access without sharing credentials. Flow: authorization request, user consent, authorization code, access token, resource access."
            },
            {
                "question": "What are message queues and when to use them?",
                "answer": "Message queues enable asynchronous communication between services. Use for decoupling services, handling traffic spikes, ensuring message delivery, and processing background tasks. Examples: RabbitMQ, Apache Kafka."
            },
            {
                "question": "Explain ACID properties in databases.",
                "answer": "ACID ensures reliable database transactions: Atomicity (all or nothing), Consistency (valid state transitions), Isolation (concurrent transaction independence), Durability (committed changes persist)."
            },
            {
                "question": "What is dependency injection?",
                "answer": "Dependency injection provides dependencies to a class rather than creating them internally. Improves testability, flexibility, and maintainability. Types: constructor, setter, interface injection."
            },
            {
                "question": "What are different authentication methods?",
                "answer": "Methods include: Basic Authentication (username/password in headers), Token-based (JWT), Session-based (server-side sessions), OAuth (third-party), Multi-factor authentication (MFA)."
            },
            {
                "question": "Explain database replication and its types.",
                "answer": "Database replication copies data across multiple servers. Master-slave: one write server, multiple read replicas. Master-master: multiple write servers. Improves availability, performance, and disaster recovery."
            },
            {
                "question": "What is GraphQL and how does it differ from REST?",
                "answer": "GraphQL is a query language for APIs allowing clients to request specific data. Unlike REST's multiple endpoints, GraphQL uses single endpoint with flexible queries, reducing over-fetching."
            },
            {
                "question": "What are webhooks?",
                "answer": "Webhooks are HTTP callbacks that notify applications of events. Instead of polling, the server pushes data to client URLs when events occur. Used for real-time notifications and integrations."
            },
            {
                "question": "Explain load balancing strategies.",
                "answer": "Load balancing distributes requests across servers: Round-robin (sequential), Weighted (based on capacity), Least connections (lowest active connections), IP hash (based on client IP), Health-based routing."
            },
            {
                "question": "What is database connection pooling and its benefits?",
                "answer": "Connection pooling manages a cache of database connections for reuse. Benefits: reduced connection overhead, better resource utilization, improved performance, controlled concurrent connections."
            },
            {
                "question": "What are different deployment strategies?",
                "answer": "Strategies include: Blue-Green (parallel environments), Rolling updates (gradual replacement), Canary (small percentage first), A/B testing (feature comparison), Rolling back (revert changes)."
            },
            {
                "question": "Explain rate limiting and its implementation.",
                "answer": "Rate limiting controls request frequency to prevent abuse. Algorithms: Token bucket (burst allowed), Leaky bucket (smooth rate), Fixed window, Sliding window. Implement using Redis, in-memory counters."
            },
            {
                "question": "What is database partitioning?",
                "answer": "Partitioning divides large tables into smaller pieces. Horizontal (sharding - by rows), Vertical (by columns), Functional (by feature). Improves query performance and manageability."
            },
            {
                "question": "What are circuit breakers in microservices?",
                "answer": "Circuit breakers prevent cascading failures by monitoring service calls. States: Closed (normal), Open (blocking calls), Half-open (testing recovery). Provides fallback mechanisms and system stability."
            },
            {
                "question": "Explain database triggers and their use cases.",
                "answer": "Triggers are special procedures that automatically execute in response to database events. Use cases: audit logging, data validation, automatic calculations, maintaining derived data, enforcing business rules."
            },
            {
                "question": "What is eventual consistency?",
                "answer": "Eventual consistency guarantees that all nodes will eventually have the same data, but not immediately. Trade-off between consistency and availability in distributed systems. Used in NoSQL databases."
            },
            {
                "question": "What are database transactions isolation levels?",
                "answer": "Isolation levels control concurrent transaction behavior: Read Uncommitted (dirty reads), Read Committed (prevents dirty reads), Repeatable Read (prevents non-repeatable reads), Serializable (prevents phantom reads)."
            },
            {
                "question": "Explain containerization and its benefits.",
                "answer": "Containerization packages applications with dependencies into portable containers. Benefits: consistency across environments, efficient resource usage, easy deployment, scalability, isolation, DevOps enablement."
            },
            {
                "question": "What is database deadlock and how to prevent it?",
                "answer": "Deadlock occurs when transactions wait for each other's locks indefinitely. Prevention: consistent lock ordering, timeout mechanisms, deadlock detection and resolution, minimizing transaction time."
            },
            {
                "question": "What are different types of caches?",
                "answer": "Cache types: Browser cache (client-side), CDN cache (edge servers), Reverse proxy cache (server-side), Database cache (query results), Application cache (in-memory data), Distributed cache (Redis)."
            },
            {
                "question": "Explain API gateway pattern.",
                "answer": "API gateway acts as a single entry point for microservices, handling cross-cutting concerns: authentication, rate limiting, request routing, response aggregation, protocol translation, monitoring."
            },
            {
                "question": "What is database connection leakage?",
                "answer": "Connection leakage occurs when database connections aren't properly closed, exhausting connection pool. Prevention: using try-finally blocks, connection pooling with timeouts, proper resource management, monitoring."
            }
        ],
        "advanced": [
            {
                "question": "How would you design a system to handle millions of requests per second?",
                "answer": "Use load balancers, horizontal scaling, caching layers (Redis/Memcached), database sharding/replication, CDNs, async processing with message queues, and consider eventual consistency for performance."
            },
            {
                "question": "Explain database sharding and its trade-offs.",
                "answer": "Sharding distributes data across multiple databases based on a shard key. Benefits: horizontal scaling, improved performance. Trade-offs: increased complexity, cross-shard queries are difficult, potential hotspots."
            },
            {
                "question": "Design a distributed cache system like Redis Cluster.",
                "answer": "Design includes: consistent hashing for data distribution, replication for availability, gossip protocol for cluster communication, automatic failover, data migration, client-side routing, memory management."
            },
            {
                "question": "How would you implement a message queue system?",
                "answer": "Components: message brokers, queues, producers, consumers, persistence layer, routing mechanisms, acknowledgments, dead letter queues, clustering, monitoring, and delivery guarantees (at-least-once, exactly-once)."
            },
            {
                "question": "Explain consensus algorithms in distributed systems.",
                "answer": "Consensus ensures agreement in distributed systems. Algorithms: Raft (leader-based), Paxos (complex but proven), PBFT (Byzantine fault tolerance), Proof-of-Work (blockchain), handling network partitions."
            },
            {
                "question": "Design a real-time analytics system.",
                "answer": "Architecture: data ingestion (Kafka), stream processing (Apache Storm/Flink), time-series databases, aggregation strategies, lambda architecture (batch + stream), caching, query optimization, visualization APIs."
            },
            {
                "question": "How would you implement database connection pooling from scratch?",
                "answer": "Implementation: connection factory, pool configuration (min/max sizes), connection validation, timeout handling, thread safety, monitoring, graceful shutdown, connection lifecycle management, pool exhaustion strategies."
            },
            {
                "question": "Explain different consistency models in distributed databases.",
                "answer": "Models: Strong consistency (immediate), Eventual consistency (delayed), Causal consistency (order preserved), Session consistency (user perspective), Monotonic read/write consistency, trade-offs with availability."
            },
            {
                "question": "Design a URL shortening service like bit.ly.",
                "answer": "Components: base62 encoding, database schema (original URL, short URL, metadata), caching layer, rate limiting, analytics, custom domains, expiration, distributed architecture, global load balancing."
            },
            {
                "question": "How would you implement a distributed lock mechanism?",
                "answer": "Approaches: database-based locks, Redis SET EX NX, ZooKeeper, etcd, Consul. Consider: lock timeout, deadlock prevention, fault tolerance, performance, exactly-once semantics, lock renewal."
            },
            {
                "question": "Explain event sourcing and CQRS patterns.",
                "answer": "Event sourcing stores events instead of current state. CQRS separates read/write models. Benefits: audit trail, temporal queries, scalability. Challenges: complexity, eventual consistency, event schema evolution."
            },
            {
                "question": "Design a chat application backend architecture.",
                "answer": "Components: WebSocket servers, message queues, user presence service, message storage, push notifications, horizontal scaling, message ordering, offline message delivery, security, media handling."
            },
            {
                "question": "How would you implement a search engine indexing system?",
                "answer": "Components: web crawler, content extraction, inverted index, ranking algorithms, distributed storage, query processing, real-time updates, horizontal scaling, relevance scoring, caching strategies."
            },
            {
                "question": "Explain database query optimization techniques.",
                "answer": "Techniques: index optimization, query rewriting, execution plan analysis, statistics maintenance, partitioning, materialized views, query caching, connection pooling, avoiding N+1 queries, bulk operations."
            },
            {
                "question": "Design a multi-tenant SaaS architecture.",
                "answer": "Approaches: shared database with tenant isolation, separate databases per tenant, hybrid model. Considerations: data isolation, performance, costs, backup/restore, compliance, schema changes, monitoring."
            },
            {
                "question": "How would you implement distributed transactions?",
                "answer": "Approaches: Two-Phase Commit (2PC), Saga pattern, Try-Confirm/Cancel (TCC). Challenges: network failures, coordinator failures, performance impact, alternatives like eventual consistency, compensating actions."
            },
            {
                "question": "Explain different database backup and disaster recovery strategies.",
                "answer": "Strategies: full backups, incremental backups, point-in-time recovery, hot standby, geographic replication, backup testing, RTO/RPO requirements, automated failover, data validation."
            },
            {
                "question": "Design a recommendation system architecture.",
                "answer": "Components: data collection, feature engineering, ML models (collaborative filtering, content-based), real-time serving, A/B testing, feedback loops, cold start problem, scalability, personalization."
            },
            {
                "question": "How would you implement a distributed file system?",
                "answer": "Components: metadata servers, data nodes, replication, consistency protocols, client libraries, failure detection, load balancing, data integrity, namespace management, performance optimization."
            },
            {
                "question": "Explain advanced caching strategies for high-traffic applications.",
                "answer": "Strategies: multi-level caching, cache warming, cache invalidation strategies, distributed caching, cache partitioning, read-through/write-through/write-behind patterns, cache stampede prevention, monitoring."
            }
        ]
    },
    "Data Scientist": {
        "easy": [
            {
                "question": "What is the difference between supervised and unsupervised learning?",
                "answer": "Supervised learning uses labeled data to train models (classification, regression). Unsupervised learning finds patterns in unlabeled data (clustering, dimensionality reduction)."
            },
            {
                "question": "What is overfitting and how can you prevent it?",
                "answer": "Overfitting occurs when a model learns training data too well and performs poorly on new data. Prevention: cross-validation, regularization, early stopping, more training data, feature selection."
            },
            {
                "question": "Explain the bias-variance tradeoff.",
                "answer": "Bias is error from oversimplifying assumptions. Variance is error from sensitivity to small fluctuations. High bias leads to underfitting, high variance to overfitting. Goal is to minimize total error."
            },
            {
                "question": "What is the difference between classification and regression?",
                "answer": "Classification predicts discrete categories or labels (spam/not spam). Regression predicts continuous numerical values (house prices, temperature). Both are supervised learning tasks."
            },
            {
                "question": "What are the main types of machine learning?",
                "answer": "Supervised learning (labeled data), Unsupervised learning (unlabeled data), Semi-supervised learning (mix of labeled/unlabeled), Reinforcement learning (learning through interaction and rewards)."
            },
            {
                "question": "What is a training set, validation set, and test set?",
                "answer": "Training set: used to train the model. Validation set: used for model selection and hyperparameter tuning. Test set: used for final model evaluation. Typical split: 60%/20%/20%."
            },
            {
                "question": "What is the difference between mean, median, and mode?",
                "answer": "Mean: average of all values. Median: middle value when data is ordered. Mode: most frequently occurring value. Each measures central tendency differently."
            },
            {
                "question": "What is correlation vs causation?",
                "answer": "Correlation indicates a statistical relationship between variables. Causation means one variable directly causes changes in another. Correlation doesn't imply causation - need controlled experiments."
            },
            {
                "question": "What are outliers and how do you detect them?",
                "answer": "Outliers are data points significantly different from others. Detection methods: statistical (Z-score, IQR), visual (box plots, scatter plots), machine learning (isolation forest, one-class SVM)."
            },
            {
                "question": "What is data preprocessing?",
                "answer": "Data preprocessing prepares raw data for analysis: cleaning (handling missing values, outliers), transformation (normalization, encoding), feature selection/engineering, data integration."
            },
            {
                "question": "What is the difference between population and sample?",
                "answer": "Population is the complete set of all items of interest. Sample is a subset of the population used for analysis. Statistical inference uses sample data to make conclusions about populations."
            },
            {
                "question": "What are the different types of data?",
                "answer": "Numerical: continuous (height, weight) and discrete (count of items). Categorical: nominal (colors, names) and ordinal (rankings, ratings). Different types require different analysis approaches."
            },
            {
                "question": "What is a hypothesis test?",
                "answer": "Hypothesis testing is a statistical method to test assumptions about populations. Define null/alternative hypotheses, collect data, calculate test statistic, compare to critical value, make decision."
            },
            {
                "question": "What is the difference between Type I and Type II errors?",
                "answer": "Type I error (false positive): rejecting a true null hypothesis. Type II error (false negative): failing to reject a false null hypothesis. Trade-off between error types based on consequences."
            },
            {
                "question": "What is a p-value?",
                "answer": "P-value is the probability of obtaining results at least as extreme as observed, assuming null hypothesis is true. Lower p-values (typically < 0.05) suggest stronger evidence against null hypothesis."
            },
            {
                "question": "What is cross-validation?",
                "answer": "Cross-validation assesses model performance by splitting data into multiple folds, training on some folds and testing on others. K-fold CV reduces overfitting and gives more robust performance estimates."
            },
            {
                "question": "What is feature engineering?",
                "answer": "Feature engineering creates new features from existing data to improve model performance. Techniques: combining features, transformations, binning, polynomial features, domain-specific knowledge."
            },
            {
                "question": "What is the curse of dimensionality?",
                "answer": "As dimensions increase, data becomes sparse and distances become less meaningful. Problems: increased computation, overfitting, visualization difficulties. Solutions: dimensionality reduction, feature selection."
            },
            {
                "question": "What are some common data visualization types?",
                "answer": "Bar charts (categorical data), histograms (distributions), scatter plots (relationships), line charts (trends over time), box plots (statistical summaries), heatmaps (correlation matrices)."
            },
            {
                "question": "What is a confusion matrix?",
                "answer": "Confusion matrix shows prediction results for classification problems. Rows: actual classes, columns: predicted classes. Diagonal shows correct predictions, off-diagonal shows errors."
            },
            {
                "question": "What is data normalization and why is it important?",
                "answer": "Normalization scales features to similar ranges (0-1 or standard normal). Important because algorithms like KNN and neural networks are sensitive to feature scales. Methods: min-max, z-score normalization."
            },
            {
                "question": "What are some common distance metrics?",
                "answer": "Euclidean distance (straight-line), Manhattan distance (city-block), Cosine distance (angle between vectors), Hamming distance (categorical data), Jaccard distance (sets)."
            },
            {
                "question": "What is the difference between parametric and non-parametric models?",
                "answer": "Parametric models have fixed number of parameters (linear regression, logistic regression). Non-parametric models grow with data size (KNN, decision trees). Trade-offs in flexibility and interpretability."
            },
            {
                "question": "What is missing data and how do you handle it?",
                "answer": "Missing data occurs when observations lack values for variables. Types: MCAR (completely random), MAR (at random), MNAR (not at random). Handling: deletion, imputation, model-based methods."
            },
            {
                "question": "What is the central limit theorem?",
                "answer": "Sample means from any population approach normal distribution as sample size increases. Enables inference about population means using normal distribution, regardless of original population distribution."
            },
            {
                "question": "What is exploratory data analysis (EDA)?",
                "answer": "EDA is initial data investigation to discover patterns, spot anomalies, test hypotheses, and check assumptions using statistical graphics and summary statistics before formal modeling."
            },
            {
                "question": "What is data mining?",
                "answer": "Data mining extracts useful patterns and knowledge from large datasets using machine learning, statistics, and database systems. Applications: market analysis, fraud detection, recommendation systems."
            },
            {
                "question": "What is business intelligence vs data science?",
                "answer": "BI focuses on reporting and analyzing past/current business performance using established metrics. Data science uses advanced analytics and machine learning to predict future trends and discover new insights."
            },
            {
                "question": "What is a data warehouse?",
                "answer": "Data warehouse is a centralized repository storing integrated data from multiple sources for reporting and analysis. Features: ETL processes, historical data, optimized for queries, dimensional modeling."
            },
            {
                "question": "What are some common statistical distributions?",
                "answer": "Normal (bell curve), Uniform (equal probability), Binomial (binary trials), Poisson (rare events), Exponential (time between events), Chi-square (categorical analysis)."
            },
            {
                "question": "What is A/B testing?",
                "answer": "A/B testing compares two versions (A and B) to determine which performs better. Randomly assign users to versions, collect data, perform statistical test to determine significance."
            },
            {
                "question": "What is the difference between data science and statistics?",
                "answer": "Statistics focuses on mathematical theory and inference methods. Data science combines statistics with programming, domain knowledge, and storytelling to solve business problems with data."
            },
            {
                "question": "What is big data and its characteristics?",
                "answer": "Big data refers to datasets too large/complex for traditional processing. Characteristics (5 Vs): Volume (size), Velocity (speed), Variety (types), Veracity (quality), Value (worth)."
            },
            {
                "question": "What is data cleaning?",
                "answer": "Data cleaning corrects or removes incorrect, corrupted, incorrectly formatted, duplicate, or incomplete data. Steps: identify issues, develop cleaning strategy, implement corrections, validate results."
            }
        ],
        "intermediate": [
            {
                "question": "How do you handle missing data in a dataset?",
                "answer": "Methods include: deletion (listwise/pairwise), imputation (mean/median/mode, KNN, regression), using algorithms that handle missing values, or creating indicator variables for missingness."
            },
            {
                "question": "What are precision, recall, and F1-score?",
                "answer": "Precision = TP/(TP+FP) - how many selected items are relevant. Recall = TP/(TP+FN) - how many relevant items are selected. F1-score is harmonic mean of precision and recall."
            },
            {
                "question": "Explain the difference between bagging and boosting.",
                "answer": "Bagging trains multiple models in parallel on different subsets (Random Forest). Boosting trains models sequentially, each correcting previous errors (AdaBoost, Gradient Boosting). Both reduce overfitting."
            },
            {
                "question": "What is regularization and its types?",
                "answer": "Regularization prevents overfitting by adding penalty terms. L1 (Lasso) adds sum of absolute coefficients, promotes sparsity. L2 (Ridge) adds sum of squared coefficients, shrinks weights. Elastic Net combines both."
            },
            {
                "question": "Explain Principal Component Analysis (PCA).",
                "answer": "PCA reduces dimensionality by finding principal components that explain maximum variance. Projects data onto lower-dimensional space while preserving most information. Used for visualization and feature reduction."
            },
            {
                "question": "What is clustering and different clustering algorithms?",
                "answer": "Clustering groups similar data points. K-means (centroid-based), Hierarchical (tree-based), DBSCAN (density-based), Gaussian Mixture Models (probabilistic). Each suited for different data types and cluster shapes."
            },
            {
                "question": "What are decision trees and their advantages/disadvantages?",
                "answer": "Decision trees use if-else conditions to make predictions. Advantages: interpretable, handles mixed data, no assumptions. Disadvantages: prone to overfitting, unstable, biased to dominant classes."
            },
            {
                "question": "Explain ROC curve and AUC.",
                "answer": "ROC curve plots True Positive Rate vs False Positive Rate at various thresholds. AUC (Area Under Curve) measures classifier performance - higher AUC means better discrimination ability."
            },
            {
                "question": "What is ensemble learning?",
                "answer": "Ensemble learning combines multiple models to improve performance. Methods: voting (majority/average), bagging (bootstrap aggregation), boosting (sequential learning), stacking (meta-learning)."
            },
            {
                "question": "What are support vector machines (SVM)?",
                "answer": "SVM finds optimal hyperplane to separate classes with maximum margin. Kernel trick handles non-linear data. Effective for high-dimensional data, but sensitive to feature scaling and parameter tuning."
            },
            {
                "question": "Explain logistic regression vs linear regression.",
                "answer": "Linear regression predicts continuous values using linear relationship. Logistic regression predicts probabilities for classification using sigmoid function. Different assumptions, evaluation metrics, and use cases."
            },
            {
                "question": "What is feature selection and its methods?",
                "answer": "Feature selection chooses relevant features to improve model performance. Methods: Filter (statistical tests), Wrapper (model-based), Embedded (built-in like Lasso). Reduces overfitting and computation."
            },
            {
                "question": "What is time series analysis?",
                "answer": "Time series analysis studies data points collected over time. Components: trend, seasonality, cyclical, irregular. Methods: ARIMA, exponential smoothing, decomposition. Applications: forecasting, anomaly detection."
            },
            {
                "question": "Explain k-nearest neighbors (KNN) algorithm.",
                "answer": "KNN classifies based on k nearest neighbors' majority vote. Non-parametric, lazy learning algorithm. Advantages: simple, effective for small datasets. Disadvantages: sensitive to irrelevant features, computationally expensive."
            },
            {
                "question": "What is naive Bayes classifier?",
                "answer": "Naive Bayes applies Bayes' theorem with naive assumption of feature independence. Types: Gaussian (continuous), Multinomial (discrete), Bernoulli (binary). Fast, works well with small datasets."
            },
            {
                "question": "What are neural networks basics?",
                "answer": "Neural networks consist of interconnected nodes (neurons) in layers. Forward propagation computes output, backpropagation updates weights. Activation functions introduce non-linearity. Universal function approximators."
            },
            {
                "question": "What is gradient descent and its variants?",
                "answer": "Gradient descent optimizes by iteratively moving towards minimum. Variants: Batch GD (full data), Stochastic GD (single sample), Mini-batch GD (subset), Adam (adaptive learning rates)."
            },
            {
                "question": "Explain dimensionality reduction techniques.",
                "answer": "Techniques reduce feature space while preserving information. Linear: PCA, LDA. Non-linear: t-SNE, UMAP, autoencoders. Benefits: visualization, noise reduction, computational efficiency, curse of dimensionality."
            },
            {
                "question": "What is cross-validation and its types?",
                "answer": "Cross-validation assesses model generalization. Types: K-fold (split into k parts), Stratified (preserve class distribution), Leave-one-out (extreme case), Time series split (temporal data)."
            },
            {
                "question": "What is statistical significance vs practical significance?",
                "answer": "Statistical significance indicates results are unlikely due to chance (p-value < 0.05). Practical significance considers if the effect size matters in real-world context. Both are important for decision-making."
            },
            {
                "question": "What is the bootstrap method?",
                "answer": "Bootstrap resamples data with replacement to estimate sampling distributions and confidence intervals. Useful when theoretical distribution is unknown or sample size is small. Non-parametric statistical method."
            },
            {
                "question": "Explain recommendation systems.",
                "answer": "Recommendation systems suggest items to users. Collaborative filtering (user-item interactions), Content-based (item features), Hybrid approaches. Challenges: cold start, sparsity, scalability."
            },
            {
                "question": "What is natural language processing (NLP) basics?",
                "answer": "NLP enables computers to understand human language. Tasks: tokenization, POS tagging, named entity recognition, sentiment analysis. Techniques: TF-IDF, word embeddings, transformer models."
            },
            {
                "question": "What are different sampling techniques?",
                "answer": "Random sampling (equal probability), Stratified sampling (preserve proportions), Cluster sampling (groups), Systematic sampling (regular intervals), Convenience sampling (availability-based)."
            },
            {
                "question": "What is model selection and evaluation?",
                "answer": "Model selection chooses best algorithm/parameters. Evaluation uses metrics (accuracy, precision, recall, RMSE). Techniques: train/validation/test split, cross-validation, grid search, random search."
            },
            {
                "question": "Explain market basket analysis.",
                "answer": "Market basket analysis finds associations between products purchased together. Uses association rules: support (frequency), confidence (conditional probability), lift (independence measure). Applications: cross-selling, layout optimization."
            },
            {
                "question": "What is time series forecasting methods?",
                "answer": "Methods include: Moving averages (simple trend), Exponential smoothing (weighted recent data), ARIMA (autoregressive integrated moving average), seasonal decomposition, machine learning approaches."
            },
            {
                "question": "What is hypothesis testing process?",
                "answer": "Process: formulate hypotheses (null/alternative), choose significance level, select test statistic, calculate p-value, make decision. Consider assumptions, effect size, power analysis."
            },
            {
                "question": "What are different types of regression?",
                "answer": "Linear regression (linear relationship), Polynomial regression (non-linear), Logistic regression (classification), Ridge/Lasso regression (regularized), Multiple regression (multiple predictors)."
            },
            {
                "question": "What is data leakage and how to prevent it?",
                "answer": "Data leakage occurs when future information influences model training. Types: target leakage (using target to create features), temporal leakage (future information). Prevention: careful feature engineering, proper time-based splits."
            }
        ],
        "advanced": [
            {
                "question": "How would you design an A/B testing framework?",
                "answer": "Define metrics, randomization strategy, sample size calculation, statistical significance testing, handling of multiple comparisons, monitoring for Simpson's paradox, and ensuring proper experiment isolation."
            },
            {
                "question": "Explain how gradient descent works and its variants.",
                "answer": "Gradient descent minimizes cost by iteratively moving in the direction of steepest descent. Variants: Batch GD (full dataset), SGD (single sample), Mini-batch GD (subset), Adam (adaptive learning rates)."
            },
            {
                "question": "Design a machine learning system for fraud detection.",
                "answer": "Components: real-time feature engineering, ensemble models, anomaly detection, feedback loops, model retraining, handling imbalanced data, explainability, regulatory compliance, scalable architecture."
            },
            {
                "question": "How would you build a recommendation engine for a large e-commerce platform?",
                "answer": "Architecture: collaborative filtering, content-based filtering, hybrid approaches, deep learning models, real-time inference, A/B testing, cold start solutions, scalability considerations, evaluation metrics."
            },
            {
                "question": "Explain advanced deep learning architectures.",
                "answer": "Architectures: CNNs (computer vision), RNNs/LSTMs (sequential data), Transformers (attention mechanism), GANs (generative models), autoencoders (unsupervised), transfer learning, fine-tuning strategies."
            },
            {
                "question": "How would you handle concept drift in production ML models?",
                "answer": "Monitoring: performance metrics, feature distribution, prediction confidence. Detection: statistical tests, drift detection algorithms. Response: model retraining, ensemble methods, adaptive learning, automated pipelines."
            },
            {
                "question": "Design a real-time personalization system.",
                "answer": "Components: stream processing, feature stores, online learning, contextual bandits, real-time model serving, caching strategies, A/B testing infrastructure, privacy considerations, latency optimization."
            },
            {
                "question": "Explain causal inference methods and their applications.",
                "answer": "Methods: randomized experiments, instrumental variables, regression discontinuity, propensity score matching, difference-in-differences. Applications: treatment effect estimation, policy evaluation, business decision making."
            },
            {
                "question": "How would you build an automated machine learning (AutoML) system?",
                "answer": "Components: automated feature engineering, model selection, hyperparameter optimization, neural architecture search, automated evaluation, model interpretation, pipeline orchestration, scalable compute resources."
            },
            {
                "question": "Explain advanced time series forecasting techniques.",
                "answer": "Techniques: Prophet (trend/seasonality), LSTM networks (deep learning), state space models, ensemble methods, external regressors, uncertainty quantification, hierarchical forecasting, anomaly detection."
            },
            {
                "question": "Design a large-scale machine learning training pipeline.",
                "answer": "Components: distributed training, data versioning, experiment tracking, model registry, automated testing, CI/CD for ML, resource management, monitoring, reproducibility, compliance."
            },
            {
                "question": "How would you implement feature engineering at scale?",
                "answer": "Architecture: feature stores, streaming processing, batch processing, feature validation, versioning, lineage tracking, serving infrastructure, monitoring, governance, collaborative development."
            },
            {
                "question": "Explain advanced optimization techniques for deep learning.",
                "answer": "Techniques: adaptive learning rates (Adam, AdaGrad), learning rate scheduling, batch normalization, dropout variants, gradient clipping, mixed precision training, distributed optimization, second-order methods."
            },
            {
                "question": "Design a multi-armed bandit system for content recommendation.",
                "answer": "Components: exploration-exploitation strategies (epsilon-greedy, UCB, Thompson sampling), contextual bandits, policy evaluation, online learning, regret minimization, personalization, scalability."
            },
            {
                "question": "How would you build a machine learning model interpretability framework?",
                "answer": "Techniques: SHAP values, LIME, permutation importance, partial dependence plots, global surrogate models, counterfactual explanations, model-agnostic methods, visualization tools, stakeholder communication."
            },
            {
                "question": "Explain advanced techniques for handling imbalanced datasets.",
                "answer": "Techniques: SMOTE variants, cost-sensitive learning, ensemble methods, anomaly detection approaches, evaluation metrics (precision-recall, F1), threshold optimization, active learning, domain expertise integration."
            },
            {
                "question": "Design a machine learning system for natural language processing at scale.",
                "answer": "Components: text preprocessing pipelines, distributed training of transformer models, model compression, serving infrastructure, multilingual support, privacy preservation, continuous learning, evaluation frameworks."
            },
            {
                "question": "How would you implement federated learning?",
                "answer": "Components: client selection, local training, secure aggregation, communication efficiency, privacy preservation, heterogeneity handling, system failures, incentive mechanisms, evaluation strategies."
            },
            {
                "question": "Explain advanced Bayesian methods in machine learning.",
                "answer": "Methods: Bayesian neural networks, Gaussian processes, variational inference, MCMC sampling, Bayesian optimization, uncertainty quantification, prior selection, computational considerations, applications."
            },
            {
                "question": "Design a machine learning platform for experimentation and production.",
                "answer": "Components: experiment management, model versioning, automated deployment, monitoring, A/B testing, feature flagging, rollback mechanisms, resource management, collaboration tools, governance."
            }
        ]
    },
    "Data Analyst": {
        "easy": [
            {
                "question": "What is the difference between data and information?",
                "answer": "Data is raw, unprocessed facts and figures, while information is processed data that has been organized and interpreted to provide meaning and context for decision-making."
            },
            {
                "question": "What are the main types of data analysis?",
                "answer": "The main types are: Descriptive (what happened), Diagnostic (why it happened), Predictive (what might happen), and Prescriptive (what should be done)."
            },
            {
                "question": "What is Excel and why is it important for data analysis?",
                "answer": "Excel is a spreadsheet application that provides data organization, calculation, visualization, and analysis tools. It's important because it's widely accessible, user-friendly, and handles most basic to intermediate data analysis tasks."
            },
            {
                "question": "What is a pivot table?",
                "answer": "A pivot table is a data summarization tool that automatically sorts, counts, and totals data stored in tables. It allows you to reorganize and summarize data to identify patterns and trends."
            },
            {
                "question": "What are the common data visualization types?",
                "answer": "Common types include bar charts (categorical data), line charts (trends over time), pie charts (proportions), scatter plots (relationships), histograms (distributions), and dashboards (multiple metrics)."
            },
            {
                "question": "What is a database?",
                "answer": "A database is an organized collection of structured information or data, typically stored electronically. It allows for efficient data storage, retrieval, management, and analysis."
            },
            {
                "question": "What is SQL?",
                "answer": "SQL (Structured Query Language) is a programming language designed for managing and querying data in relational databases. It's used to retrieve, insert, update, and delete data."
            },
            {
                "question": "What is data cleaning?",
                "answer": "Data cleaning is the process of identifying and correcting or removing errors, inconsistencies, and inaccuracies in datasets to improve data quality for analysis."
            },
            {
                "question": "What are key performance indicators (KPIs)?",
                "answer": "KPIs are measurable values that demonstrate how effectively a company or department is achieving key business objectives. They help track progress and performance over time."
            },
            {
                "question": "What is a dashboard?",
                "answer": "A dashboard is a visual display of key metrics and data points relevant to a particular objective or business process, typically presented on a single screen for easy monitoring."
            },
            {
                "question": "What is the difference between qualitative and quantitative data?",
                "answer": "Quantitative data is numerical and measurable (numbers, counts, measurements), while qualitative data is descriptive and categorical (opinions, descriptions, categories)."
            },
            {
                "question": "What are common data file formats?",
                "answer": "Common formats include CSV (comma-separated values), Excel files (.xlsx), JSON (JavaScript Object Notation), XML, and database formats like SQL dumps."
            },
            {
                "question": "What is data validation?",
                "answer": "Data validation is the process of ensuring data accuracy, completeness, and quality by checking that data meets specified criteria and business rules before analysis."
            },
            {
                "question": "What is a trend in data analysis?",
                "answer": "A trend is a general direction or pattern of change in data over time, showing whether values are increasing, decreasing, or remaining stable."
            },
            {
                "question": "What are outliers in data?",
                "answer": "Outliers are data points that are significantly different from other observations in a dataset. They can indicate errors, unusual events, or important insights."
            },
            {
                "question": "What is data aggregation?",
                "answer": "Data aggregation is the process of gathering and summarizing data from multiple sources or records to provide consolidated information, like calculating totals, averages, or counts."
            },
            {
                "question": "What is a correlation?",
                "answer": "Correlation measures the statistical relationship between two variables, indicating how closely they move together. It ranges from -1 to +1, where 0 means no relationship."
            },
            {
                "question": "What is sampling in data analysis?",
                "answer": "Sampling is the process of selecting a subset of data from a larger population to analyze, when it's impractical or impossible to analyze the entire dataset."
            },
            {
                "question": "What is data interpretation?",
                "answer": "Data interpretation is the process of making sense of numerical data by analyzing patterns, trends, and relationships to draw meaningful conclusions and insights."
            },
            {
                "question": "What are data sources?",
                "answer": "Data sources are the origins of data, including databases, files, APIs, web scraping, surveys, sensors, social media, and external data providers."
            },
            {
                "question": "What is data profiling?",
                "answer": "Data profiling is the process of examining and analyzing data to understand its structure, content, quality, and relationships before performing analysis."
            },
            {
                "question": "What is a report in business context?",
                "answer": "A business report is a document that presents organized information and analysis on specific topics to help stakeholders make informed decisions."
            },
            {
                "question": "What are charts and when to use them?",
                "answer": "Charts are visual representations of data. Use bar charts for comparisons, line charts for trends, pie charts for parts of a whole, and scatter plots for relationships."
            },
            {
                "question": "What is data entry?",
                "answer": "Data entry is the process of inputting data into a computer system or database, ensuring accuracy and completeness of information for analysis."
            },
            {
                "question": "What is basic statistics in data analysis?",
                "answer": "Basic statistics include measures like mean (average), median (middle value), mode (most frequent), standard deviation (spread), and percentiles for data summarization."
            },
            {
                "question": "What is a data model?",
                "answer": "A data model is a conceptual representation of data structures, relationships, and rules that define how data is organized and accessed in a system."
            },
            {
                "question": "What are business metrics?",
                "answer": "Business metrics are quantifiable measures used to track and assess the status of specific business processes, performance, and success toward objectives."
            },
            {
                "question": "What is data visualization software?",
                "answer": "Data visualization software creates charts, graphs, and interactive dashboards from data. Examples include Tableau, Power BI, Excel, and Google Data Studio."
            },
            {
                "question": "What is data quality?",
                "answer": "Data quality refers to the accuracy, completeness, consistency, reliability, and timeliness of data, which directly impacts the validity of analysis results."
            },
            {
                "question": "What are filters in data analysis?",
                "answer": "Filters are tools used to display only data that meets specific criteria, allowing analysts to focus on relevant subsets of data for targeted analysis."
            }
        ],
        "intermediate": [
            {
                "question": "How do you perform data validation and quality assessment?",
                "answer": "Data validation involves checking for completeness, accuracy, consistency, and integrity. Use techniques like data profiling, outlier detection, duplicate identification, format validation, and business rule verification."
            },
            {
                "question": "What are advanced Excel functions for data analysis?",
                "answer": "Advanced functions include VLOOKUP/HLOOKUP for data matching, INDEX/MATCH for flexible lookups, array formulas, SUMIFS/COUNTIFS for conditional calculations, and What-If analysis tools."
            },
            {
                "question": "How do you create effective data visualizations?",
                "answer": "Choose appropriate chart types for data, use clear titles and labels, maintain consistent color schemes, avoid clutter, highlight key insights, and consider the audience's needs and technical level."
            },
            {
                "question": "What is SQL JOINs and when to use each type?",
                "answer": "JOINs combine data from multiple tables: INNER JOIN (matching records only), LEFT JOIN (all records from left table), RIGHT JOIN (all records from right table), FULL OUTER JOIN (all records from both tables)."
            },
            {
                "question": "How do you handle missing data in analysis?",
                "answer": "Options include deletion (listwise/pairwise), imputation (mean/median/mode substitution), using algorithms that handle missing values, or creating indicator variables for missingness patterns."
            },
            {
                "question": "What are statistical measures of central tendency and dispersion?",
                "answer": "Central tendency: mean, median, mode. Dispersion: range, variance, standard deviation, interquartile range. These describe data distribution and variability for analysis insights."
            },
            {
                "question": "How do you design and build effective dashboards?",
                "answer": "Define clear objectives, identify key metrics, choose appropriate visualizations, organize layout logically, ensure real-time or regular updates, and test with end users for usability."
            },
            {
                "question": "What is cohort analysis and how is it used?",
                "answer": "Cohort analysis tracks groups of users/customers over time based on shared characteristics or experiences, helping understand behavior patterns, retention rates, and lifecycle value."
            },
            {
                "question": "How do you perform trend analysis?",
                "answer": "Identify time-series data, clean and organize chronologically, apply moving averages or regression analysis, identify seasonal patterns, and use forecasting techniques to predict future trends."
            },
            {
                "question": "What are data warehousing concepts?",
                "answer": "Data warehouses centralize data from multiple sources for analysis. Key concepts include ETL processes, star/snowflake schemas, fact and dimension tables, and OLAP cubes."
            },
            {
                "question": "How do you measure and improve data quality?",
                "answer": "Establish data quality metrics (accuracy, completeness, consistency), implement validation rules, create data quality dashboards, and develop processes for continuous monitoring and improvement."
            },
            {
                "question": "What is A/B testing in data analysis?",
                "answer": "A/B testing compares two versions (A and B) to determine which performs better. It involves random assignment, statistical significance testing, and careful interpretation of results."
            },
            {
                "question": "How do you analyze customer segmentation?",
                "answer": "Use techniques like RFM analysis (Recency, Frequency, Monetary), clustering algorithms, demographic analysis, and behavioral patterns to group customers for targeted strategies."
            },
            {
                "question": "What are advanced SQL techniques for analysis?",
                "answer": "Window functions, CTEs (Common Table Expressions), subqueries, aggregation functions, conditional logic (CASE statements), and stored procedures for complex data manipulation."
            },
            {
                "question": "How do you validate analytical results?",
                "answer": "Cross-validate with different methods, check for statistical significance, perform sensitivity analysis, compare with historical data, and get peer review of methodology and conclusions."
            },
            {
                "question": "What is regression analysis and its applications?",
                "answer": "Regression analysis examines relationships between variables to predict outcomes. Applications include sales forecasting, risk assessment, pricing analysis, and identifying key business drivers."
            },
            {
                "question": "How do you handle large datasets efficiently?",
                "answer": "Use database optimization, indexing, data sampling, chunking data processing, cloud computing resources, and appropriate tools like SQL, Python, or specialized analytics platforms."
            },
            {
                "question": "What are data mining techniques for business analysis?",
                "answer": "Techniques include clustering (customer segmentation), association rules (market basket analysis), classification (risk scoring), and anomaly detection for fraud or quality issues."
            },
            {
                "question": "How do you communicate findings to non-technical stakeholders?",
                "answer": "Use clear visualizations, avoid jargon, focus on business impact, provide actionable insights, tell a story with data, and tailor complexity to audience understanding."
            },
            {
                "question": "What is time series analysis?",
                "answer": "Time series analysis examines data points collected over time to identify trends, seasonal patterns, cyclical behavior, and forecast future values using techniques like moving averages and exponential smoothing."
            },
            {
                "question": "How do you ensure data privacy and compliance?",
                "answer": "Implement data governance policies, use data anonymization/pseudonymization, control access permissions, document data lineage, and comply with regulations like GDPR or HIPAA."
            },
            {
                "question": "What are business intelligence tools and their capabilities?",
                "answer": "BI tools like Tableau, Power BI, and Looker provide data visualization, reporting, dashboards, self-service analytics, and integration capabilities for business decision-making."
            },
            {
                "question": "How do you perform competitive analysis using data?",
                "answer": "Collect competitor data through market research, web scraping, industry reports, benchmark against key metrics, identify market positioning, and track competitive movements over time."
            },
            {
                "question": "What is predictive analytics in business context?",
                "answer": "Predictive analytics uses historical data, statistical algorithms, and machine learning to forecast future outcomes, helping businesses anticipate trends, risks, and opportunities."
            },
            {
                "question": "How do you design data collection strategies?",
                "answer": "Define data requirements, identify sources, determine collection methods, establish quality standards, plan storage and processing, and ensure compliance with privacy regulations."
            }
        ],
        "advanced": [
            {
                "question": "How would you design a comprehensive data governance framework?",
                "answer": "Establish data ownership roles, create data quality standards, implement metadata management, define data lifecycle policies, ensure regulatory compliance, and build monitoring systems with clear escalation procedures."
            },
            {
                "question": "How do you build and optimize a real-time analytics pipeline?",
                "answer": "Design streaming architecture with tools like Kafka/Kinesis, implement real-time processing with Spark/Flink, create low-latency dashboards, optimize for throughput and reliability, and ensure data quality in streaming context."
            },
            {
                "question": "How would you approach advanced customer lifetime value analysis?",
                "answer": "Implement predictive CLV models using survival analysis, cohort-based projections, incorporate multiple touchpoints, account for churn probability, and create actionable segmentation strategies for marketing optimization."
            },
            {
                "question": "How do you implement advanced anomaly detection systems?",
                "answer": "Use statistical methods (z-score, IQR), machine learning algorithms (isolation forest, one-class SVM), time-series decomposition, ensemble methods, and create automated alerting with minimal false positives."
            },
            {
                "question": "How would you design a scalable data architecture for analytics?",
                "answer": "Design data lakehouse architecture, implement proper data partitioning, use cloud-native services, ensure data lineage tracking, optimize for query performance, and plan for disaster recovery and compliance."
            },
            {
                "question": "How do you build advanced attribution models for marketing?",
                "answer": "Implement multi-touch attribution using Markov chains, algorithmic attribution models, account for incrementality, handle cross-device tracking, and validate models against experimental data."
            },
            {
                "question": "How would you approach building a recommendation system using data analysis?",
                "answer": "Implement collaborative filtering, content-based filtering, hybrid approaches, handle cold start problems, use A/B testing for evaluation, and optimize for business metrics beyond accuracy."
            },
            {
                "question": "How do you design and implement advanced forecasting models?",
                "answer": "Use ensemble methods combining ARIMA, exponential smoothing, and machine learning models, handle multiple seasonalities, incorporate external factors, validate with proper backtesting, and quantify uncertainty."
            },
            {
                "question": "How would you optimize business processes using advanced analytics?",
                "answer": "Apply process mining techniques, use operations research methods, implement simulation modeling, optimize resource allocation, and create continuous improvement feedback loops with measurable KPIs."
            },
            {
                "question": "How do you handle complex multi-dimensional analysis?",
                "answer": "Design OLAP cubes, implement dimensional modeling with star/snowflake schemas, use advanced SQL window functions, create hierarchical analysis capabilities, and optimize query performance for large datasets."
            },
            {
                "question": "How would you build an advanced data quality monitoring system?",
                "answer": "Implement automated quality checks, create data quality scorecards, use statistical process control methods, build alerting systems, track quality trends over time, and integrate with data governance workflows."
            },
            {
                "question": "How do you approach advanced pricing optimization analysis?",
                "answer": "Use price elasticity modeling, competitive intelligence analysis, implement dynamic pricing algorithms, account for market conditions and customer segments, and measure cannibalization effects."
            },
            {
                "question": "How would you design a comprehensive business performance measurement system?",
                "answer": "Create balanced scorecards with leading/lagging indicators, implement cascading KPIs across organization levels, build automated performance monitoring, and establish data-driven decision-making processes."
            },
            {
                "question": "How do you implement advanced risk analytics frameworks?",
                "answer": "Build risk scoring models, implement stress testing scenarios, use Monte Carlo simulations, create early warning systems, and develop comprehensive risk reporting with regulatory compliance."
            },
            {
                "question": "How would you approach building a data-driven culture in an organization?",
                "answer": "Establish data literacy programs, create self-service analytics capabilities, implement data governance, measure data usage metrics, incentivize data-driven decisions, and build center of excellence."
            },
            {
                "question": "How do you handle complex data integration from multiple sources?",
                "answer": "Design ETL/ELT pipelines, implement data quality checks, handle schema evolution, use master data management, create data lineage tracking, and ensure real-time synchronization where needed."
            },
            {
                "question": "How would you build advanced churn prediction and prevention systems?",
                "answer": "Implement ensemble machine learning models, create customer health scores, design intervention strategies, use survival analysis, and build closed-loop systems to measure intervention effectiveness."
            },
            {
                "question": "How do you design advanced experimentation frameworks?",
                "answer": "Implement multi-armed bandit testing, handle network effects, use advanced statistical methods like CUPED, design proper randomization strategies, and build automated experiment analysis systems."
            },
            {
                "question": "How would you approach building intelligent data discovery systems?",
                "answer": "Implement automated pattern recognition, use natural language processing for insights generation, create smart alerting systems, build recommendation engines for analysis, and use AI for automated report generation."
            },
            {
                "question": "How do you optimize supply chain operations using advanced analytics?",
                "answer": "Build demand forecasting models, optimize inventory levels using operations research, implement supplier risk analysis, create scenario planning capabilities, and use real-time optimization algorithms."
            }
        ]
    },
    "Business Analyst": {
        "easy": [
            {
                "question": "What is the role of a Business Analyst?",
                "answer": "A Business Analyst bridges the gap between IT and business by analyzing business processes, identifying requirements, and recommending solutions to improve efficiency and achieve business objectives."
            },
            {
                "question": "What are functional requirements vs non-functional requirements?",
                "answer": "Functional requirements describe what the system should do (features and functionality). Non-functional requirements describe how the system should perform (performance, security, usability, reliability)."
            },
            {
                "question": "What is requirements gathering?",
                "answer": "Requirements gathering is the process of collecting, documenting, and analyzing business needs and stakeholder requirements to define what a solution must deliver."
            },
            {
                "question": "What are stakeholders in business analysis?",
                "answer": "Stakeholders are individuals, groups, or organizations who can affect or are affected by a project. They include sponsors, users, customers, developers, and business representatives."
            },
            {
                "question": "What is a use case?",
                "answer": "A use case is a detailed description of how users will interact with a system to accomplish a specific goal. It describes the steps, actors, and expected outcomes."
            },
            {
                "question": "What is the difference between verification and validation?",
                "answer": "Verification ensures the product is built according to specifications (are we building it right?). Validation ensures the product meets user needs (are we building the right thing?)."
            },
            {
                "question": "What is a business process?",
                "answer": "A business process is a collection of structured activities or tasks that produce a specific service or product for customers. It defines how work flows through an organization."
            },
            {
                "question": "What is a workflow diagram?",
                "answer": "A workflow diagram is a visual representation of the steps, decisions, and flow of activities in a business process, showing how work moves from start to completion."
            },
            {
                "question": "What is scope creep?",
                "answer": "Scope creep is the uncontrolled expansion of project scope without adjustments to time, cost, and resources. It occurs when new features are added beyond the original requirements."
            },
            {
                "question": "What is a project charter?",
                "answer": "A project charter is a document that formally authorizes a project, defines its objectives, scope, stakeholders, and high-level requirements, providing direction and authority to proceed."
            },
            {
                "question": "What are user stories?",
                "answer": "User stories are short, simple descriptions of features told from the perspective of the user. They follow the format: 'As a [user], I want [goal] so that [benefit]'."
            },
            {
                "question": "What is the software development lifecycle (SDLC)?",
                "answer": "SDLC is a framework that defines the steps involved in developing software systems, typically including planning, analysis, design, implementation, testing, deployment, and maintenance."
            },
            {
                "question": "What is change management?",
                "answer": "Change management is the systematic approach to dealing with change in an organization, including processes, tools, and techniques to manage the people side of change."
            },
            {
                "question": "What is a feasibility study?",
                "answer": "A feasibility study evaluates the practicality and viability of a proposed project, assessing technical, economic, operational, and schedule feasibility before proceeding."
            },
            {
                "question": "What is documentation in business analysis?",
                "answer": "Documentation includes all written materials that record requirements, processes, decisions, and project information. It ensures knowledge transfer and provides reference for future use."
            },
            {
                "question": "What is a gap analysis?",
                "answer": "Gap analysis identifies the difference between current state (as-is) and desired future state (to-be), helping determine what needs to be done to achieve business objectives."
            },
            {
                "question": "What are acceptance criteria?",
                "answer": "Acceptance criteria are specific conditions that must be met for a deliverable to be accepted by stakeholders. They define the boundaries and success criteria for requirements."
            },
            {
                "question": "What is a business case?",
                "answer": "A business case is a document that justifies the investment in a project by outlining benefits, costs, risks, and expected return on investment to support decision-making."
            },
            {
                "question": "What is process mapping?",
                "answer": "Process mapping is the visual documentation of business processes, showing activities, decisions, inputs, outputs, and responsible parties to understand and improve workflows."
            },
            {
                "question": "What is quality assurance in business analysis?",
                "answer": "Quality assurance ensures that business analysis work products meet defined standards and requirements, including reviewing documents, testing solutions, and validating deliverables."
            },
            {
                "question": "What are business rules?",
                "answer": "Business rules are statements that define or constrain aspects of business operations. They guide decisions and ensure consistency in business processes and systems."
            },
            {
                "question": "What is requirements traceability?",
                "answer": "Requirements traceability is the ability to track requirements throughout the project lifecycle, from origin through implementation, ensuring all requirements are addressed."
            },
            {
                "question": "What is a wireframe?",
                "answer": "A wireframe is a basic visual guide showing the structure and layout of a webpage or application, focusing on functionality and content rather than visual design."
            },
            {
                "question": "What is user acceptance testing (UAT)?",
                "answer": "UAT is testing performed by end users to verify that a system meets business requirements and is ready for deployment in the production environment."
            },
            {
                "question": "What is a project timeline?",
                "answer": "A project timeline is a visual representation of project tasks, milestones, and deadlines arranged chronologically, helping track progress and manage project schedules."
            }
        ],
        "intermediate": [
            {
                "question": "How do you conduct effective stakeholder analysis?",
                "answer": "Identify all stakeholders, assess their influence and interest levels, categorize them using power/interest grids, understand their needs and concerns, and develop appropriate engagement strategies for each group."
            },
            {
                "question": "What techniques do you use for requirements elicitation?",
                "answer": "Techniques include interviews, workshops, surveys, observation, document analysis, prototyping, brainstorming, focus groups, and job shadowing to gather comprehensive requirements."
            },
            {
                "question": "How do you handle conflicting requirements from different stakeholders?",
                "answer": "Facilitate discussions between stakeholders, understand underlying business needs, use prioritization techniques, seek compromise solutions, escalate to appropriate decision-makers, and document decisions made."
            },
            {
                "question": "What is the MoSCoW prioritization method?",
                "answer": "MoSCoW categorizes requirements as Must have (critical), Should have (important), Could have (desirable), and Won't have this time (future consideration) to prioritize features and manage scope."
            },
            {
                "question": "How do you create effective process flow diagrams?",
                "answer": "Use standard symbols, define clear start/end points, show decision points and alternate paths, include swimlanes for responsibilities, validate with stakeholders, and maintain appropriate level of detail."
            },
            {
                "question": "What is business process reengineering?",
                "answer": "BPR is the radical redesign of business processes to achieve dramatic improvements in performance, efficiency, and effectiveness by questioning existing processes and designing new ones."
            },
            {
                "question": "How do you manage changing requirements during a project?",
                "answer": "Establish change control processes, assess impact on timeline/budget/scope, get stakeholder approval for changes, update documentation, communicate changes to all affected parties, and track change metrics."
            },
            {
                "question": "What is SWOT analysis and how is it used?",
                "answer": "SWOT analyzes Strengths, Weaknesses, Opportunities, and Threats to evaluate business situations, make strategic decisions, and identify areas for improvement or competitive advantage."
            },
            {
                "question": "How do you validate business requirements?",
                "answer": "Use techniques like reviews, walkthroughs, prototyping, modeling, test cases, stakeholder sign-off, peer reviews, and traceability analysis to ensure requirements are correct and complete."
            },
            {
                "question": "What is the difference between Agile and Waterfall methodologies?",
                "answer": "Waterfall is sequential with defined phases and extensive upfront planning. Agile is iterative with frequent deliveries, adaptive planning, and continuous stakeholder collaboration."
            },
            {
                "question": "How do you create and maintain a requirements traceability matrix?",
                "answer": "Create a matrix linking requirements to their sources, design elements, test cases, and deliverables. Maintain it throughout the project to ensure all requirements are addressed and tested."
            },
            {
                "question": "What are different types of testing in software projects?",
                "answer": "Types include unit testing, integration testing, system testing, acceptance testing, performance testing, security testing, and regression testing, each serving specific validation purposes."
            },
            {
                "question": "How do you conduct cost-benefit analysis?",
                "answer": "Identify all costs (development, implementation, maintenance) and benefits (increased revenue, cost savings, efficiency gains), quantify them, calculate ROI/NPV, and assess payback period."
            },
            {
                "question": "What is root cause analysis and when do you use it?",
                "answer": "Root cause analysis identifies underlying causes of problems using techniques like 5 Whys, fishbone diagrams, or fault tree analysis to address core issues rather than symptoms."
            },
            {
                "question": "How do you design effective user interfaces based on requirements?",
                "answer": "Understand user needs and workflows, create user personas, design intuitive navigation, follow usability principles, create wireframes/mockups, and validate designs with users."
            },
            {
                "question": "What is business process modeling and notation (BPMN)?",
                "answer": "BPMN is a standardized graphical notation for modeling business processes, providing common language for stakeholders to understand, analyze, and improve business workflows."
            },
            {
                "question": "How do you measure and track project success?",
                "answer": "Define success criteria upfront, establish KPIs and metrics, track progress against baselines, measure business value delivered, gather stakeholder feedback, and conduct post-implementation reviews."
            },
            {
                "question": "What is data modeling and why is it important?",
                "answer": "Data modeling creates conceptual representations of data structures and relationships. It's important for understanding data requirements, ensuring data integrity, and guiding database design."
            },
            {
                "question": "How do you facilitate effective requirements workshops?",
                "answer": "Plan agenda and objectives, invite right participants, prepare materials, use facilitation techniques, encourage participation, document outcomes, follow up on action items, and manage conflicts."
            },
            {
                "question": "What is configuration management in business analysis?",
                "answer": "Configuration management controls and tracks changes to requirements documents and other project artifacts, ensuring version control, change approval, and impact assessment."
            },
            {
                "question": "How do you approach vendor selection and management?",
                "answer": "Define evaluation criteria, create RFPs, assess vendor capabilities, negotiate contracts, establish SLAs, manage vendor relationships, and monitor performance against agreements."
            },
            {
                "question": "What is business architecture and its components?",
                "answer": "Business architecture describes organizational structure, processes, capabilities, and information flows. Components include business model, organizational structure, process maps, and capability models."
            },
            {
                "question": "How do you handle resistance to change in organizations?",
                "answer": "Understand sources of resistance, communicate benefits clearly, involve stakeholders in planning, provide training and support, address concerns, and celebrate early wins."
            },
            {
                "question": "What is risk analysis and management in projects?",
                "answer": "Risk analysis identifies, assesses, and prioritizes potential project risks. Risk management involves planning mitigation strategies, monitoring risks, and implementing contingency plans."
            }
        ],
        "advanced": [
            {
                "question": "How would you design an enterprise-wide business transformation strategy?",
                "answer": "Conduct comprehensive current state analysis, define target operating model, identify transformation initiatives, create roadmap with interdependencies, establish governance structure, and design change management strategy with success metrics."
            },
            {
                "question": "How do you implement advanced business process optimization?",
                "answer": "Use process mining tools, apply lean six sigma methodologies, implement process automation, design performance monitoring systems, create continuous improvement frameworks, and establish process governance."
            },
            {
                "question": "How would you approach building a business capability model?",
                "answer": "Identify core business functions, map capabilities to business outcomes, assess current capability maturity, define target state, create capability roadmaps, and align with strategic objectives and technology investments."
            },
            {
                "question": "How do you design complex stakeholder engagement frameworks?",
                "answer": "Create stakeholder ecosystem maps, develop influence network analysis, design multi-channel communication strategies, implement feedback loops, establish governance committees, and create engagement metrics."
            },
            {
                "question": "How would you implement organization-wide requirements management?",
                "answer": "Establish requirements governance, implement enterprise requirements tools, create standardized templates and processes, build traceability across portfolio, and develop requirements quality metrics."
            },
            {
                "question": "How do you approach digital transformation business analysis?",
                "answer": "Assess digital maturity, identify automation opportunities, design customer journey maps, evaluate technology impacts, create digital operating models, and develop transformation success metrics."
            },
            {
                "question": "How would you design advanced business intelligence and analytics solutions?",
                "answer": "Define information architecture, create data governance framework, design self-service analytics capabilities, implement real-time dashboards, and establish data-driven decision-making processes."
            },
            {
                "question": "How do you handle complex regulatory compliance requirements?",
                "answer": "Map regulations to business processes, implement compliance controls, create audit trails, design monitoring systems, establish risk management frameworks, and maintain regulatory change management."
            },
            {
                "question": "How would you approach merger and acquisition business analysis?",
                "answer": "Conduct due diligence analysis, identify synergy opportunities, assess integration complexities, design target operating model, create integration roadmaps, and develop success metrics."
            },
            {
                "question": "How do you design enterprise architecture alignment strategies?",
                "answer": "Map business capabilities to technology components, assess architecture gaps, create integration strategies, design governance frameworks, and establish architecture evolution roadmaps."
            },
            {
                "question": "How would you implement advanced customer experience optimization?",
                "answer": "Design customer journey mapping, implement omnichannel experience strategies, create customer feedback systems, design personalization frameworks, and establish experience metrics and optimization processes."
            },
            {
                "question": "How do you approach building intelligent automation strategies?",
                "answer": "Identify automation opportunities, assess process standardization needs, design bot governance frameworks, implement exception handling, create human-in-the-loop processes, and establish automation ROI metrics."
            },
            {
                "question": "How would you design advanced portfolio management frameworks?",
                "answer": "Create portfolio governance structure, implement strategic alignment processes, design resource optimization models, establish portfolio metrics, and create value delivery tracking systems."
            },
            {
                "question": "How do you handle complex multi-vendor ecosystem management?",
                "answer": "Design vendor governance frameworks, create integration management processes, establish performance monitoring systems, implement risk management strategies, and develop vendor relationship optimization."
            },
            {
                "question": "How would you approach building data monetization strategies?",
                "answer": "Assess data assets value, identify monetization opportunities, design data product frameworks, create pricing models, implement data governance, and establish revenue tracking systems."
            },
            {
                "question": "How do you design advanced business continuity frameworks?",
                "answer": "Conduct business impact analysis, design recovery strategies, implement monitoring systems, create testing frameworks, establish communication plans, and develop resilience metrics."
            },
            {
                "question": "How would you implement complex organizational change management?",
                "answer": "Design change impact assessment, create multi-level communication strategies, implement training programs, establish change champion networks, and develop change readiness and adoption metrics."
            },
            {
                "question": "How do you approach building innovation management systems?",
                "answer": "Create innovation governance frameworks, design idea management processes, implement portfolio prioritization, establish innovation metrics, and create culture transformation strategies."
            },
            {
                "question": "How would you design advanced performance management systems?",
                "answer": "Create balanced scorecards, implement cascading KPI frameworks, design predictive analytics capabilities, establish benchmarking processes, and create performance improvement methodologies."
            },
            {
                "question": "How do you handle complex regulatory technology implementations?",
                "answer": "Design regulatory change management processes, implement automated compliance monitoring, create reporting frameworks, establish risk assessment methodologies, and develop regulatory technology roadmaps."
            }
        ]
    },
    "Financial Analyst": {
        "easy": [
            {
                "question": "What are the three main financial statements?",
                "answer": "The three main financial statements are the Income Statement (shows revenues and expenses), Balance Sheet (shows assets, liabilities, and equity), and Cash Flow Statement (shows cash inflows and outflows)."
            },
            {
                "question": "What is the difference between profit and cash flow?",
                "answer": "Profit is the difference between revenues and expenses on an accrual basis, while cash flow is the actual movement of cash in and out of a business during a specific period."
            },
            {
                "question": "What is ROI (Return on Investment)?",
                "answer": "ROI is a financial metric that measures the efficiency of an investment by calculating the ratio of net profit to the initial cost of investment, expressed as a percentage."
            },
            {
                "question": "What is the difference between revenue and profit?",
                "answer": "Revenue is the total income generated from sales before any expenses are deducted, while profit is what remains after subtracting all expenses from revenue."
            },
            {
                "question": "What are assets and liabilities?",
                "answer": "Assets are resources owned by a company that have economic value (cash, inventory, equipment). Liabilities are debts or obligations owed to others (loans, accounts payable)."
            },
            {
                "question": "What is working capital?",
                "answer": "Working capital is the difference between current assets and current liabilities, measuring a company's short-term liquidity and ability to meet immediate obligations."
            },
            {
                "question": "What is depreciation?",
                "answer": "Depreciation is the allocation of an asset's cost over its useful life, representing the decrease in value due to wear, tear, and obsolescence."
            },
            {
                "question": "What is the difference between fixed and variable costs?",
                "answer": "Fixed costs remain constant regardless of production volume (rent, salaries), while variable costs change proportionally with production levels (raw materials, direct labor)."
            },
            {
                "question": "What is budgeting?",
                "answer": "Budgeting is the process of creating a plan for income and expenses over a specific period, helping organizations allocate resources and control spending."
            },
            {
                "question": "What is variance analysis?",
                "answer": "Variance analysis compares actual financial results to budgeted or expected amounts, identifying differences and analyzing the causes of those variances."
            },
            {
                "question": "What is gross margin?",
                "answer": "Gross margin is the percentage of revenue remaining after deducting the cost of goods sold, calculated as (Revenue - COGS) / Revenue × 100."
            },
            {
                "question": "What are current assets?",
                "answer": "Current assets are resources expected to be converted to cash or consumed within one year, including cash, accounts receivable, inventory, and short-term investments."
            },
            {
                "question": "What is accounts receivable?",
                "answer": "Accounts receivable represents money owed to a company by customers for goods or services delivered but not yet paid for."
            },
            {
                "question": "What is break-even analysis?",
                "answer": "Break-even analysis determines the point where total revenues equal total costs, indicating the minimum sales level needed to avoid losses."
            },
            {
                "question": "What is a P&L statement?",
                "answer": "A P&L (Profit & Loss) statement, also called an income statement, shows a company's revenues, expenses, and profit or loss over a specific period."
            },
            {
                "question": "What is equity?",
                "answer": "Equity represents the ownership interest in a company, calculated as total assets minus total liabilities, showing the net worth of the business."
            },
            {
                "question": "What is financial forecasting?",
                "answer": "Financial forecasting is the process of predicting future financial outcomes based on historical data, market trends, and business plans."
            },
            {
                "question": "What are financial ratios used for?",
                "answer": "Financial ratios analyze company performance by comparing different financial statement items, helping assess profitability, liquidity, efficiency, and financial health."
            },
            {
                "question": "What is cash flow from operations?",
                "answer": "Cash flow from operations measures cash generated or used by a company's core business activities, excluding investing and financing activities."
            },
            {
                "question": "What is the accounting equation?",
                "answer": "The accounting equation is Assets = Liabilities + Equity, which must always balance and forms the foundation of double-entry bookkeeping."
            },
            {
                "question": "What is EBITDA?",
                "answer": "EBITDA stands for Earnings Before Interest, Taxes, Depreciation, and Amortization, providing a measure of operational profitability."
            },
            {
                "question": "What is cost of capital?",
                "answer": "Cost of capital is the rate of return a company must earn on its investments to maintain its current stock price and attract investors."
            },
            {
                "question": "What is financial planning?",
                "answer": "Financial planning involves setting financial goals, creating strategies to achieve them, and regularly monitoring and adjusting plans based on performance."
            },
            {
                "question": "What is liquidity?",
                "answer": "Liquidity refers to how easily an asset can be converted to cash without significantly affecting its price, or a company's ability to meet short-term obligations."
            },
            {
                "question": "What is market capitalization?",
                "answer": "Market capitalization is the total value of a company's shares in the stock market, calculated by multiplying share price by the number of outstanding shares."
            }
        ],
        "intermediate": [
            {
                "question": "How do you perform financial statement analysis?",
                "answer": "Conduct horizontal analysis (trends over time), vertical analysis (common-size statements), ratio analysis (liquidity, profitability, leverage), and compare against industry benchmarks and competitors."
            },
            {
                "question": "What are the key financial ratios and their interpretations?",
                "answer": "Liquidity ratios (current, quick), profitability ratios (ROE, ROA, profit margin), leverage ratios (debt-to-equity), and efficiency ratios (inventory turnover, receivables turnover) measure different aspects of financial health."
            },
            {
                "question": "How do you build a financial model?",
                "answer": "Start with historical data, identify key drivers, build revenue and cost assumptions, create income statement and balance sheet projections, include cash flow analysis, and perform sensitivity analysis."
            },
            {
                "question": "What is DCF (Discounted Cash Flow) analysis?",
                "answer": "DCF analysis values investments by estimating future cash flows and discounting them to present value using an appropriate discount rate, considering the time value of money."
            },
            {
                "question": "How do you assess investment opportunities?",
                "answer": "Use NPV (Net Present Value), IRR (Internal Rate of Return), payback period, and profitability index. Consider risks, strategic fit, market conditions, and alternative investments."
            },
            {
                "question": "What is capital budgeting?",
                "answer": "Capital budgeting is the process of evaluating and selecting long-term investments that align with company strategy, considering cash flows, risks, and returns."
            },
            {
                "question": "How do you analyze credit risk?",
                "answer": "Evaluate financial ratios, cash flow stability, debt service coverage, industry conditions, management quality, collateral, and credit history to assess default probability."
            },
            {
                "question": "What is working capital management?",
                "answer": "Managing current assets and liabilities to optimize cash flow, including inventory management, accounts receivable collection, accounts payable timing, and cash management."
            },
            {
                "question": "How do you perform competitor financial analysis?",
                "answer": "Compare financial ratios, growth rates, profitability metrics, market share, and operational efficiency. Use industry benchmarking and identify competitive advantages or weaknesses."
            },
            {
                "question": "What is sensitivity analysis in financial modeling?",
                "answer": "Sensitivity analysis examines how changes in key assumptions (sales growth, margins, discount rates) affect financial outcomes, helping assess risks and uncertainties."
            },
            {
                "question": "How do you evaluate merger and acquisition opportunities?",
                "answer": "Conduct due diligence, perform valuation analysis, assess synergies, analyze strategic fit, evaluate integration costs, and consider regulatory and market factors."
            },
            {
                "question": "What is cost of equity and how do you calculate it?",
                "answer": "Cost of equity is the return required by shareholders. Calculate using CAPM (Cost of Equity = Risk-free rate + Beta × Market risk premium) or dividend growth model."
            },
            {
                "question": "How do you analyze seasonal business patterns?",
                "answer": "Use time series analysis, seasonal decomposition, moving averages, and year-over-year comparisons. Adjust forecasts and cash flow planning for seasonal variations."
            },
            {
                "question": "What is enterprise value and how does it differ from market cap?",
                "answer": "Enterprise value (Market cap + Debt - Cash) represents total company value to all stakeholders. Market cap only reflects equity value to shareholders."
            },
            {
                "question": "How do you perform industry analysis?",
                "answer": "Analyze industry structure, competitive forces (Porter's Five Forces), growth trends, regulatory environment, key success factors, and benchmark financial performance."
            },
            {
                "question": "What is financial risk management?",
                "answer": "Identifying, measuring, and managing financial risks including market risk, credit risk, liquidity risk, and operational risk through hedging, diversification, and controls."
            },
            {
                "question": "How do you analyze a company's capital structure?",
                "answer": "Evaluate debt-to-equity ratios, debt maturity profile, interest coverage ratios, covenant compliance, and assess optimal capital structure based on industry and business model."
            },
            {
                "question": "What is scenario analysis?",
                "answer": "Scenario analysis evaluates financial outcomes under different assumptions (best case, base case, worst case) to understand potential risks and opportunities."
            },
            {
                "question": "How do you value a company using multiples?",
                "answer": "Use comparable company analysis with multiples like P/E, EV/EBITDA, P/B ratios. Select appropriate peer companies and adjust for differences in growth, profitability, and risk."
            },
            {
                "question": "What is the difference between GAAP and IFRS?",
                "answer": "GAAP (Generally Accepted Accounting Principles) is US-based, while IFRS (International Financial Reporting Standards) is global. They differ in recognition, measurement, and disclosure requirements."
            },
            {
                "question": "How do you analyze cash conversion cycle?",
                "answer": "Calculate days in inventory, days sales outstanding, and days payable outstanding. Optimize by reducing inventory, collecting receivables faster, and extending payables."
            },
            {
                "question": "What is economic value added (EVA)?",
                "answer": "EVA measures economic profit by subtracting cost of capital from net operating profit after taxes, indicating whether a company creates or destroys shareholder value."
            },
            {
                "question": "How do you perform budget variance analysis?",
                "answer": "Compare actual results to budget, identify significant variances, analyze root causes (volume, price, efficiency), and recommend corrective actions or budget adjustments."
            },
            {
                "question": "What is foreign exchange risk and how do you hedge it?",
                "answer": "FX risk arises from currency fluctuations affecting cash flows. Hedge using forward contracts, options, natural hedging, or netting to minimize exposure."
            }
        ],
        "advanced": [
            {
                "question": "How would you design a comprehensive financial planning and analysis framework?",
                "answer": "Build integrated financial models with driver-based planning, implement rolling forecasts, create scenario planning capabilities, establish performance monitoring dashboards, and develop strategic analytics to support decision-making."
            },
            {
                "question": "How do you implement advanced capital allocation optimization?",
                "answer": "Develop portfolio optimization models, implement real options valuation, create capital allocation frameworks considering strategic value, use advanced risk-adjusted return metrics, and design capital allocation governance processes."
            },
            {
                "question": "How would you approach building sophisticated credit risk models?",
                "answer": "Implement probability of default models, loss given default analysis, exposure at default calculations, create stress testing frameworks, and develop early warning systems with machine learning techniques."
            },
            {
                "question": "How do you design advanced financial derivatives strategies?",
                "answer": "Develop hedging strategies using options, swaps, and forwards, implement dynamic hedging models, create risk management frameworks, and design optimal derivative structures for specific exposures."
            },
            {
                "question": "How would you build a comprehensive enterprise risk management system?",
                "answer": "Create risk taxonomy and measurement frameworks, implement Monte Carlo simulations, develop stress testing scenarios, build risk dashboards, and establish risk-adjusted performance metrics."
            },
            {
                "question": "How do you approach complex merger modeling and synergy analysis?",
                "answer": "Build detailed pro forma models, quantify revenue and cost synergies, model integration costs, perform accretion/dilution analysis, and create post-merger integration tracking systems."
            },
            {
                "question": "How would you design advanced portfolio optimization models?",
                "answer": "Implement mean-variance optimization, Black-Litterman models, risk parity strategies, factor-based optimization, and create dynamic rebalancing algorithms with transaction cost considerations."
            },
            {
                "question": "How do you build sophisticated valuation models for complex securities?",
                "answer": "Use Monte Carlo simulations for path-dependent options, implement binomial and trinomial trees, create partial differential equation models, and develop structured product valuations."
            },
            {
                "question": "How would you implement advanced financial forecasting systems?",
                "answer": "Build machine learning forecasting models, implement time series analysis with multiple variables, create ensemble forecasting methods, and develop real-time forecast updating systems."
            },
            {
                "question": "How do you design complex capital structure optimization?",
                "answer": "Model optimal debt-equity mix considering tax benefits, financial distress costs, implement rating agency models, create dynamic capital structure strategies, and design contingent capital instruments."
            },
            {
                "question": "How would you approach building advanced performance attribution systems?",
                "answer": "Implement factor-based attribution models, create benchmark analysis frameworks, develop risk-adjusted performance metrics, and design multi-level attribution (security, sector, style)."
            },
            {
                "question": "How do you create sophisticated liquidity management frameworks?",
                "answer": "Model cash flow forecasting with uncertainty, implement liquidity stress testing, create funding optimization models, and design contingent liquidity facilities management."
            },
            {
                "question": "How would you design advanced transfer pricing models?",
                "answer": "Implement economic profit allocation methods, create risk-adjusted transfer pricing, develop advance pricing agreement frameworks, and design intercompany financing optimization."
            },
            {
                "question": "How do you build complex regulatory capital models?",
                "answer": "Implement Basel III frameworks, create stress testing models, develop internal capital adequacy assessment processes, and design regulatory reporting automation systems."
            },
            {
                "question": "How would you approach building algorithmic trading strategies?",
                "answer": "Develop statistical arbitrage models, implement machine learning-based trading signals, create execution algorithms, design risk management systems, and build backtesting frameworks."
            },
            {
                "question": "How do you design advanced ESG (Environmental, Social, Governance) investment frameworks?",
                "answer": "Create ESG scoring models, implement sustainability risk assessment, develop impact measurement systems, and design ESG-integrated valuation models with materiality assessments."
            },
            {
                "question": "How would you build comprehensive financial crime detection systems?",
                "answer": "Implement anomaly detection algorithms, create network analysis for suspicious patterns, develop machine learning models for fraud detection, and design real-time monitoring systems."
            },
            {
                "question": "How do you approach building advanced fixed income analytics?",
                "answer": "Implement duration and convexity models, create yield curve analysis systems, develop credit spread modeling, design structured product analytics, and build mortgage-backed securities models."
            },
            {
                "question": "How would you design sophisticated business valuation frameworks?",
                "answer": "Create multi-method valuation approaches, implement real options valuation, develop sum-of-the-parts analysis, design comparable transactions analysis, and build industry-specific valuation models."
            },
            {
                "question": "How do you implement advanced financial simulation and optimization?",
                "answer": "Build Monte Carlo simulation engines, implement stochastic process modeling, create optimization algorithms for portfolio construction, and design scenario generation systems."
            }
        ]
    },
    "Sales Representative": {
        "easy": [
            {
                "question": "What are the key stages of the sales process?",
                "answer": "The key stages are: Prospecting (finding leads), Qualifying (identifying potential), Presenting (demonstrating value), Handling objections, Closing (finalizing sale), and Follow-up (maintaining relationships)."
            },
            {
                "question": "What is the difference between a lead and a prospect?",
                "answer": "A lead is any potential customer contact, while a prospect is a qualified lead who has been identified as having a need, budget, authority, and timeline to make a purchase."
            },
            {
                "question": "What are some effective prospecting methods?",
                "answer": "Effective methods include cold calling, email outreach, social media engagement, networking events, referrals, trade shows, content marketing, and warm introductions."
            },
            {
                "question": "What is a sales funnel?",
                "answer": "A sales funnel is a visual representation of the customer journey from initial awareness through purchase, showing how prospects move through different stages and where they may drop out."
            },
            {
                "question": "What are common sales objections?",
                "answer": "Common objections include price concerns, lack of need, timing issues, trust/credibility questions, competition comparisons, and decision-maker availability."
            },
            {
                "question": "What is active listening in sales?",
                "answer": "Active listening involves fully concentrating on what the customer is saying, asking clarifying questions, paraphrasing to confirm understanding, and responding appropriately to build trust and identify needs."
            },
            {
                "question": "What is a sales quota?",
                "answer": "A sales quota is a target amount of sales revenue, units, or activities (calls, meetings) that a salesperson is expected to achieve within a specific time period."
            },
            {
                "question": "What is customer relationship management (CRM)?",
                "answer": "CRM is a system and strategy for managing interactions with customers and prospects, tracking sales activities, storing contact information, and analyzing customer data to improve relationships."
            },
            {
                "question": "What is cross-selling and upselling?",
                "answer": "Cross-selling is offering complementary products to existing customers, while upselling is encouraging customers to purchase a higher-end version or additional features of their current choice."
            },
            {
                "question": "What is a value proposition?",
                "answer": "A value proposition is a clear statement explaining how your product or service solves customer problems, delivers benefits, and why customers should choose you over competitors."
            },
            {
                "question": "What is consultative selling?",
                "answer": "Consultative selling focuses on understanding customer needs through questions and listening, then providing solutions that address those specific needs rather than pushing products."
            },
            {
                "question": "What are sales metrics?",
                "answer": "Sales metrics are measurements used to track performance, including conversion rates, average deal size, sales cycle length, pipeline value, and activity metrics like calls and meetings."
            },
            {
                "question": "What is rapport building?",
                "answer": "Rapport building is establishing trust and connection with customers through finding common ground, showing genuine interest, active listening, and creating comfortable interactions."
            },
            {
                "question": "What is a sales territory?",
                "answer": "A sales territory is a defined geographic area, industry segment, or customer group assigned to a salesperson for which they are responsible for generating sales."
            },
            {
                "question": "What is customer retention?",
                "answer": "Customer retention refers to keeping existing customers engaged and continuing to purchase, which is typically more cost-effective than acquiring new customers."
            },
            {
                "question": "What is a sales presentation?",
                "answer": "A sales presentation is a structured communication where salespeople demonstrate how their product or service addresses customer needs, often including features, benefits, and proof points."
            },
            {
                "question": "What is closing a sale?",
                "answer": "Closing is the process of finalizing a sale by asking for the customer's commitment to purchase, handling final objections, and completing the transaction."
            },
            {
                "question": "What is lead qualification?",
                "answer": "Lead qualification is the process of determining whether a prospect has the need, budget, authority, and timeline to make a purchase, often using frameworks like BANT."
            },
            {
                "question": "What is a sales pipeline?",
                "answer": "A sales pipeline is a visual representation of prospects at different stages of the sales process, helping track deal progress and forecast future sales."
            },
            {
                "question": "What is customer segmentation?",
                "answer": "Customer segmentation is dividing customers into groups based on characteristics like demographics, behavior, needs, or value to tailor sales and marketing approaches."
            },
            {
                "question": "What is a sales call?",
                "answer": "A sales call is a conversation between a salesperson and prospect or customer, either by phone or in person, aimed at advancing the sales process or maintaining relationships."
            },
            {
                "question": "What is follow-up in sales?",
                "answer": "Follow-up involves maintaining contact with prospects and customers after initial meetings or sales to build relationships, provide additional information, and identify new opportunities."
            },
            {
                "question": "What is objection handling?",
                "answer": "Objection handling is the process of addressing customer concerns, doubts, or resistance during the sales process through listening, understanding, and providing appropriate responses."
            },
            {
                "question": "What is sales coaching?",
                "answer": "Sales coaching is ongoing development and guidance provided to salespeople to improve their skills, performance, and achieve their goals through feedback and training."
            },
            {
                "question": "What is market research in sales?",
                "answer": "Market research involves gathering information about target markets, customer needs, competitors, and industry trends to inform sales strategies and approaches."
            }
        ],
        "intermediate": [
            {
                "question": "How do you develop and execute a strategic sales plan?",
                "answer": "Analyze market opportunities, set SMART goals, identify target segments, develop go-to-market strategies, create action plans with timelines, allocate resources, and establish metrics for tracking progress."
            },
            {
                "question": "What techniques do you use for complex B2B sales?",
                "answer": "Build relationships with multiple stakeholders, understand decision-making processes, create compelling business cases, use consultative selling, develop proposal strategies, and manage long sales cycles."
            },
            {
                "question": "How do you handle price negotiations effectively?",
                "answer": "Focus on value rather than price, understand customer's budget constraints, offer flexible pricing options, bundle solutions, create win-win scenarios, and know when to walk away."
            },
            {
                "question": "What is solution selling and how do you implement it?",
                "answer": "Solution selling focuses on identifying customer pain points and providing comprehensive solutions. Implement by asking diagnostic questions, understanding business impacts, and presenting integrated solutions."
            },
            {
                "question": "How do you manage a complex sales cycle?",
                "answer": "Map stakeholder influence, create milestone-based timelines, maintain regular touchpoints, address concerns proactively, provide ongoing value, and use CRM to track all interactions."
            },
            {
                "question": "What strategies do you use for account management?",
                "answer": "Develop account plans, identify growth opportunities, build strong relationships, provide exceptional service, monitor satisfaction, and create strategic partnerships with key accounts."
            },
            {
                "question": "How do you conduct effective sales forecasting?",
                "answer": "Analyze historical data, assess pipeline health, consider market conditions, use probability weighting, review with team members, and adjust based on leading indicators."
            },
            {
                "question": "What is social selling and how do you leverage it?",
                "answer": "Use LinkedIn and other platforms to build professional networks, share valuable content, engage with prospects, research decision-makers, and create online credibility."
            },
            {
                "question": "How do you compete against established competitors?",
                "answer": "Differentiate through unique value propositions, build strong relationships, understand competitor weaknesses, highlight your advantages, provide superior service, and create switching incentives."
            },
            {
                "question": "What techniques do you use for qualifying enterprise opportunities?",
                "answer": "Use MEDDIC framework (Metrics, Economic buyer, Decision criteria, Decision process, Identify pain, Champion), understand business cases, and validate budget authority."
            },
            {
                "question": "How do you build and maintain a strong sales pipeline?",
                "answer": "Consistent prospecting activities, qualify opportunities rigorously, maintain regular follow-up, track pipeline metrics, address bottlenecks, and continuously add new prospects."
            },
            {
                "question": "What role does storytelling play in sales?",
                "answer": "Stories make presentations memorable, create emotional connections, demonstrate value through examples, overcome objections with proof points, and help customers visualize success."
            },
            {
                "question": "How do you handle multiple stakeholders in complex sales?",
                "answer": "Map stakeholder influence and interests, tailor messages to each audience, identify and work with champions, address different concerns, and coordinate decision-making processes."
            },
            {
                "question": "What are effective closing techniques?",
                "answer": "Assumptive close, alternative choice, urgency close, summary close, and trial close. Use appropriate technique based on customer readiness and situation."
            },
            {
                "question": "How do you recover from lost sales?",
                "answer": "Analyze reasons for loss, maintain professional relationships, ask for feedback, address concerns, stay in touch for future opportunities, and learn from the experience."
            },
            {
                "question": "What is channel sales and how do you manage partners?",
                "answer": "Selling through intermediaries like distributors or resellers. Manage by providing training, support, incentives, clear agreements, and maintaining communication."
            },
            {
                "question": "How do you use data and analytics in sales?",
                "answer": "Track performance metrics, analyze customer behavior, identify patterns, optimize sales processes, predict outcomes, and make data-driven decisions about territories and targets."
            },
            {
                "question": "What strategies work for selling to C-level executives?",
                "answer": "Focus on business outcomes, prepare thoroughly, be concise, demonstrate ROI, understand strategic priorities, build credibility, and speak their language about business impact."
            },
            {
                "question": "How do you handle sales territory management?",
                "answer": "Analyze territory potential, prioritize high-value accounts, plan travel efficiently, allocate time based on opportunity size, and track territory performance metrics."
            },
            {
                "question": "What is consultative needs analysis?",
                "answer": "Deep discovery process using open-ended questions to understand customer challenges, decision criteria, success metrics, and current situation to develop tailored solutions."
            },
            {
                "question": "How do you build long-term customer relationships?",
                "answer": "Provide ongoing value, maintain regular communication, understand evolving needs, deliver on promises, seek feedback, and position yourself as a trusted advisor."
            },
            {
                "question": "What role does emotional intelligence play in sales?",
                "answer": "EI helps read customer emotions, build rapport, handle stress, manage relationships, communicate effectively, and adapt selling style to different personality types."
            },
            {
                "question": "How do you handle sales team collaboration?",
                "answer": "Share best practices, support team members, participate in team meetings, collaborate on large deals, provide feedback, and maintain healthy competition."
            },
            {
                "question": "What strategies work for overcoming customer inertia?",
                "answer": "Create urgency through limited-time offers, demonstrate cost of inaction, provide risk mitigation, offer trial periods, and show competitive threats."
            }
        ],
        "advanced": [
            {
                "question": "How would you design and implement a comprehensive sales transformation strategy?",
                "answer": "Conduct current state assessment, define future vision, redesign sales processes, implement technology solutions, develop change management plans, create training programs, and establish success metrics."
            },
            {
                "question": "How do you build and optimize complex channel partner ecosystems?",
                "answer": "Develop partner strategy, create tiered partner programs, implement partner enablement platforms, design incentive structures, build co-selling processes, and establish performance monitoring systems."
            },
            {
                "question": "How would you approach global sales expansion strategies?",
                "answer": "Conduct market analysis, adapt to local cultures, establish legal entities, build local teams, customize products/messaging, develop pricing strategies, and create scalable operations."
            },
            {
                "question": "How do you implement advanced sales analytics and AI?",
                "answer": "Deploy predictive analytics for lead scoring, implement conversation intelligence, use AI for personalization, create dynamic pricing models, and build performance optimization algorithms."
            },
            {
                "question": "How would you design enterprise account-based marketing and selling?",
                "answer": "Identify target accounts, create account insights, develop personalized campaigns, align sales and marketing, create account-specific content, and implement multi-touch orchestration."
            },
            {
                "question": "How do you build sophisticated sales compensation and incentive systems?",
                "answer": "Design role-based compensation plans, create tiered incentive structures, implement SPIFs and contests, balance individual and team rewards, and ensure alignment with business objectives."
            },
            {
                "question": "How would you approach complex sales process optimization?",
                "answer": "Map current processes, identify bottlenecks, implement process automation, create standardized methodologies, build quality gates, and establish continuous improvement frameworks."
            },
            {
                "question": "How do you implement advanced customer success and expansion strategies?",
                "answer": "Create health scoring systems, implement expansion playbooks, build customer advocacy programs, design renewal optimization, and create value realization frameworks."
            },
            {
                "question": "How would you build comprehensive sales enablement platforms?",
                "answer": "Centralize content management, create interactive training programs, implement sales tools integration, build performance tracking, and design mobile-first experiences."
            },
            {
                "question": "How do you approach complex pricing and revenue optimization?",
                "answer": "Implement dynamic pricing models, create value-based pricing strategies, design bundling and packaging, optimize discount structures, and use competitive intelligence."
            },
            {
                "question": "How would you design advanced sales forecasting and pipeline management?",
                "answer": "Build predictive models, implement AI-driven forecasting, create scenario planning, design pipeline health metrics, and establish forecast accuracy improvements."
            },
            {
                "question": "How do you build strategic customer relationship management systems?",
                "answer": "Design 360-degree customer views, implement relationship mapping, create influence networks, build strategic account plans, and establish executive relationship programs."
            },
            {
                "question": "How would you implement sophisticated competitor analysis and positioning?",
                "answer": "Build competitive intelligence systems, create battlecards, implement win-loss analysis, design positioning strategies, and establish competitor monitoring processes."
            },
            {
                "question": "How do you approach building sales leadership development programs?",
                "answer": "Create competency frameworks, design leadership assessments, implement coaching programs, build succession planning, and establish mentorship networks."
            },
            {
                "question": "How would you design complex sales technology stack integration?",
                "answer": "Assess technology needs, design integration architecture, implement data synchronization, create user experience optimization, and establish governance processes."
            },
            {
                "question": "How do you build advanced market segmentation and targeting?",
                "answer": "Use advanced analytics for segmentation, create ideal customer profiles, implement predictive targeting, design segment-specific strategies, and build market expansion models."
            },
            {
                "question": "How would you approach building innovative sales methodologies?",
                "answer": "Research best practices, design custom methodologies, create training curricula, implement adoption strategies, measure effectiveness, and continuously optimize approaches."
            },
            {
                "question": "How do you implement complex multi-product and solution selling?",
                "answer": "Create solution frameworks, design cross-selling strategies, implement configuration tools, build proposal automation, and establish collaborative selling processes."
            },
            {
                "question": "How would you design advanced sales performance optimization?",
                "answer": "Build performance analytics, implement coaching algorithms, create improvement plans, design skill development paths, and establish performance prediction models."
            },
            {
                "question": "How do you approach building strategic industry specialization?",
                "answer": "Develop industry expertise, create vertical solutions, build industry partnerships, design specialized go-to-market strategies, and establish thought leadership programs."
            }
        ]
    },
    "Full Stack Developer": {
        "easy": [
            {
                "question": "What is the difference between frontend and backend development?",
                "answer": "Frontend development focuses on user interface and user experience (client-side), while backend development handles server-side logic, databases, and API development."
            },
            {
                "question": "What is an API and why is it important?",
                "answer": "API (Application Programming Interface) allows different software applications to communicate with each other. It defines methods of communication between software components."
            },
            {
                "question": "What is the difference between HTTP and HTTPS?",
                "answer": "HTTP transfers data in plain text, while HTTPS encrypts data using SSL/TLS. HTTPS provides security, authentication, and data integrity."
            },
            {
                "question": "What are the main components of a web application?",
                "answer": "Main components include: Frontend (user interface), Backend (server logic), Database (data storage), Web server (hosting), and APIs (communication layer)."
            },
            {
                "question": "What is version control and why is it important?",
                "answer": "Version control tracks changes to code over time, enables collaboration, maintains history, allows branching/merging, and provides backup. Git is the most popular system."
            }
        ],
        "intermediate": [
            {
                "question": "Explain the MVC architecture pattern.",
                "answer": "MVC separates application into Model (data/logic), View (presentation), and Controller (user input handling). Promotes separation of concerns and maintainable code."
            },
            {
                "question": "What are RESTful APIs and their principles?",
                "answer": "REST APIs follow principles: stateless communication, uniform interface, client-server separation, cacheable responses, layered system, and optional code-on-demand."
            },
            {
                "question": "Explain database relationships (one-to-one, one-to-many, many-to-many).",
                "answer": "One-to-one: each record relates to one record. One-to-many: one record relates to multiple records. Many-to-many: multiple records relate to multiple records through junction table."
            },
            {
                "question": "What is authentication vs authorization?",
                "answer": "Authentication verifies user identity (login). Authorization determines what authenticated users can access (permissions). Often implemented with tokens, sessions, or OAuth."
            },
            {
                "question": "Explain the difference between SQL and NoSQL databases.",
                "answer": "SQL databases are relational with fixed schemas, ACID properties. NoSQL databases are non-relational, flexible schemas, designed for horizontal scaling. Each suits different use cases."
            }
        ],
        "advanced": [
            {
                "question": "Design a scalable e-commerce platform architecture.",
                "answer": "Architecture includes microservices (user, product, order, payment), load balancers, CDN, caching layers, message queues, database sharding, containerization, monitoring, and CI/CD pipelines."
            },
            {
                "question": "How would you implement real-time features in a web application?",
                "answer": "Implement using WebSockets for bidirectional communication, Server-Sent Events for server-to-client updates, or modern solutions like Socket.io, with proper scaling using message brokers."
            },
            {
                "question": "Explain microservices architecture and its trade-offs.",
                "answer": "Microservices break applications into small, independent services. Benefits: scalability, technology diversity, team autonomy. Trade-offs: complexity, network latency, data consistency challenges."
            },
            {
                "question": "How would you optimize full-stack application performance?",
                "answer": "Frontend: code splitting, lazy loading, CDN, compression. Backend: caching, database optimization, connection pooling. Infrastructure: load balancing, horizontal scaling, monitoring."
            },
            {
                "question": "Design a real-time chat application with offline support.",
                "answer": "Architecture: WebSocket servers, message queues, database for persistence, push notifications, service workers for offline functionality, synchronization mechanisms, and conflict resolution."
            }
        ]
    }
}

def populate_roles():
    """Populate the roles table with comprehensive role set"""
    roles = [
        ("Frontend Developer", "Develops user interfaces and client-side applications using HTML, CSS, JavaScript, and modern frameworks"),
        ("Backend Developer", "Develops server-side logic, APIs, and database interactions using various programming languages and frameworks"),
        ("Full Stack Developer", "Works on both frontend and backend development with comprehensive web development skills"),
        ("Data Scientist", "Analyzes data, builds predictive models, and derives insights using statistical methods and machine learning"),
        ("Data Analyst", "Interprets data and creates business reports and visualizations to support decision making"),
        ("DevOps Engineer", "Manages infrastructure, deployment pipelines, and ensures reliable software delivery"),
        ("Mobile Developer", "Creates mobile applications for iOS, Android, and cross-platform solutions"),
        ("QA Engineer", "Tests software for quality assurance, creates test plans, and ensures product reliability"),
        ("Software Architect", "Designs high-level software architecture and makes technical decisions for complex systems"),
        ("Machine Learning Engineer", "Implements ML models in production, builds ML pipelines, and scales ML systems"),
        ("Cloud Engineer", "Manages cloud infrastructure, implements cloud solutions, and ensures scalability"),
        ("Product Manager", "Defines product strategy, requirements, and coordinates between technical and business teams"),
        ("Business Analyst", "Analyzes business processes, requirements, and bridges gap between business and technical teams"),
        ("Financial Analyst", "Analyzes financial data, creates models, and provides insights for investment and business decisions"),
        ("Sales Representative", "Manages client relationships, drives revenue growth, and closes deals using consultative selling approaches"),
        ("Cybersecurity Analyst", "Protects systems from security threats, implements security measures, and monitors for vulnerabilities"),
        ("Database Administrator", "Manages and maintains database systems, ensures performance and data integrity")
    ]
    
    for role_name, description in roles:
        try:
            # Check if role already exists
            existing = execute_query(
                "SELECT id FROM roles WHERE role_name = ?",
                (role_name,),
                fetch=True
            )
            
            if not existing:
                execute_query(
                    "INSERT INTO roles (role_name, description) VALUES (?, ?)",
                    (role_name, description)
                )
                print(f"✓ Added role: {role_name}")
            else:
                print(f"⚠ Role already exists: {role_name}")
                
        except Exception as e:
            print(f"✗ Error adding role {role_name}: {e}")

def populate_questions():
    """Populate the questions table with comprehensive question set"""
    total_questions_added = 0
    
    for role_name, difficulties in SAMPLE_QUESTIONS.items():
        # Get role ID
        role = execute_query(
            "SELECT id FROM roles WHERE role_name = ?",
            (role_name,),
            fetch=True
        )
        
        if not role:
            print(f"✗ Role not found: {role_name}")
            continue
            
        role_id = role[0]['id']
        role_questions_added = 0
        
        for difficulty, questions in difficulties.items():
            difficulty_count = 0
            for q_data in questions:
                try:
                    # Check if question already exists
                    existing = execute_query(
                        "SELECT id FROM questions WHERE role_id = ? AND difficulty = ? AND question = ?",
                        (role_id, difficulty, q_data['question']),
                        fetch=True
                    )
                    
                    if not existing:
                        execute_query(
                            "INSERT INTO questions (role_id, difficulty, question, answer) VALUES (?, ?, ?, ?)",
                            (role_id, difficulty, q_data['question'], q_data['answer'])
                        )
                        difficulty_count += 1
                        role_questions_added += 1
                        total_questions_added += 1
                    else:
                        print(f"⚠ Question already exists for {role_name} ({difficulty})")
                        
                except Exception as e:
                    print(f"✗ Error adding question for {role_name}: {e}")
            
            if difficulty_count > 0:
                print(f"✓ Added {difficulty_count} {difficulty} questions for {role_name}")
        
        print(f"📝 Total questions added for {role_name}: {role_questions_added}")
    
    print(f"\n🎯 Grand total questions added: {total_questions_added}")

def get_question_stats():
    """Display comprehensive statistics about questions in the database"""
    try:
        # Get detailed statistics
        stats = execute_query("""
            SELECT r.role_name, q.difficulty, COUNT(*) as count
            FROM questions q
            JOIN roles r ON q.role_id = r.id
            GROUP BY r.role_name, q.difficulty
            ORDER BY r.role_name, 
                CASE q.difficulty 
                    WHEN 'easy' THEN 1 
                    WHEN 'intermediate' THEN 2 
                    WHEN 'advanced' THEN 3 
                END
        """, fetch=True)
        
        # Get total counts
        total_stats = execute_query("""
            SELECT 
                COUNT(*) as total_questions,
                COUNT(DISTINCT role_id) as total_roles,
                COUNT(CASE WHEN difficulty = 'easy' THEN 1 END) as total_easy,
                COUNT(CASE WHEN difficulty = 'intermediate' THEN 1 END) as total_intermediate,
                COUNT(CASE WHEN difficulty = 'advanced' THEN 1 END) as total_advanced
            FROM questions q
        """, fetch=True)
        
        print("\n" + "="*70)
        print("📊 COMPREHENSIVE QUESTION STATISTICS")
        print("="*70)
        
        if total_stats:
            ts = total_stats[0]
            print(f"🎯 TOTAL QUESTIONS: {ts['total_questions']}")
            print(f"👥 TOTAL ROLES: {ts['total_roles']}")
            print(f"🟢 Easy Questions: {ts['total_easy']}")
            print(f"🟡 Intermediate Questions: {ts['total_intermediate']}")
            print(f"🔴 Advanced Questions: {ts['total_advanced']}")
        
        print("\n" + "-"*70)
        print("📋 BREAKDOWN BY ROLE AND DIFFICULTY")
        print("-"*70)
        
        current_role = None
        role_total = 0
        
        for stat in stats:
            if current_role != stat['role_name']:
                if current_role is not None:
                    print(f"    💯 Role Total: {role_total} questions")
                    print()
                current_role = stat['role_name']
                role_total = 0
                print(f"🎓 {current_role}:")
            
            # Add emoji indicators for difficulty levels
            emoji = {"easy": "🟢", "intermediate": "🟡", "advanced": "🔴"}
            print(f"    {emoji[stat['difficulty']]} {stat['difficulty'].capitalize()}: {stat['count']} questions")
            role_total += stat['count']
        
        # Print total for last role
        if current_role is not None:
            print(f"    💯 Role Total: {role_total} questions")
        
        print("\n" + "="*70)
        
    except Exception as e:
        print(f"✗ Error getting statistics: {e}")

def clear_all_questions():
    """Clear all questions from the database (useful for fresh start)"""
    try:
        result = execute_query("DELETE FROM questions")
        print("🧹 Cleared all existing questions from database")
        return True
    except Exception as e:
        print(f"✗ Error clearing questions: {e}")
        return False

def main():
    """Main function to populate the database with comprehensive question set"""
    print("🚀 Starting comprehensive database population...")
    print("📚 This will add 100+ questions per major role (300+ total)")
    
    # Ask for confirmation
    response = input("\nDo you want to clear existing questions first? (y/N): ").lower()
    if response == 'y':
        if clear_all_questions():
            print("✅ Database cleared successfully")
        else:
            print("❌ Failed to clear database. Continuing anyway...")
    
    try:
        # Populate roles first
        print("\n📝 Populating roles...")
        populate_roles()
        
        # Then populate comprehensive question set
        print("\n❓ Populating comprehensive question bank...")
        print("   This includes:")
        print("   • Frontend Developer: ~100 questions")
        print("   • Backend Developer: ~100 questions") 
        print("   • Data Scientist: ~100 questions")
        print("   • Full Stack Developer: ~15 questions")
        print()
        
        populate_questions()
        
        # Show comprehensive statistics
        get_question_stats()
        
        print("\n✅ Database population completed successfully!")
        print("🎉 Your interview system now has comprehensive question coverage!")
        
    except Exception as e:
        print(f"\n💥 Error during database population: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()