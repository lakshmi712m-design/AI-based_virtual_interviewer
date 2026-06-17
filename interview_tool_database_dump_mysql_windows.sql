-- MySQL Database Dump for Interview Tool
-- Generated on: 2025-11-22 04:23:34
-- Database: interview_tool
-- Compatible with MySQL 5.7+ and Windows
-- Total Records: 17 roles, 204 questions, 4 users

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
SET AUTOCOMMIT = 0;
START TRANSACTION;
SET time_zone = "+00:00";

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

-- Database: interview_tool
CREATE DATABASE IF NOT EXISTS interview_tool DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE interview_tool;

-- --------------------------------------------------------

-- Table structure for table `roles`
DROP TABLE IF EXISTS `roles`;
CREATE TABLE `roles` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `role_name` varchar(255) NOT NULL,
  `description` text,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `role_name` (`role_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

-- Table structure for table `questions`
DROP TABLE IF EXISTS `questions`;
CREATE TABLE `questions` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `role_id` int(11) DEFAULT NULL,
  `difficulty` enum('easy','intermediate','advanced') NOT NULL,
  `question` text NOT NULL,
  `answer` text,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `role_id` (`role_id`),
  CONSTRAINT `questions_ibfk_1` FOREIGN KEY (`role_id`) REFERENCES `roles` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

-- Table structure for table `users`
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `username` varchar(255) NOT NULL,
  `email` varchar(255) NOT NULL,
  `password` varchar(255) NOT NULL,
  `first_name` varchar(255) DEFAULT NULL,
  `last_name` varchar(255) DEFAULT NULL,
  `phone` varchar(50) DEFAULT NULL,
  `date_of_birth` date DEFAULT NULL,
  `profile_picture` varchar(500) DEFAULT NULL,
  `bio` text,
  `current_position` varchar(255) DEFAULT NULL,
  `experience_level` varchar(50) DEFAULT 'entry',
  `preferred_interview_duration` int(11) DEFAULT 5,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

-- Table structure for table `user_resumes`
DROP TABLE IF EXISTS `user_resumes`;
CREATE TABLE `user_resumes` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) DEFAULT NULL,
  `filename` varchar(255) NOT NULL,
  `file_path` varchar(500) NOT NULL,
  `extracted_text` longtext,
  `skills` json DEFAULT NULL,
  `experience_years` int(11) DEFAULT NULL,
  `suggested_roles` json DEFAULT NULL,
  `uploaded_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `user_resumes_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

-- Table structure for table `interview_sessions`
DROP TABLE IF EXISTS `interview_sessions`;
CREATE TABLE `interview_sessions` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) DEFAULT NULL,
  `role_id` int(11) DEFAULT NULL,
  `duration_minutes` int(11) DEFAULT 5,
  `duration_seconds` int(11) DEFAULT NULL,
  `questions_asked` json DEFAULT NULL,
  `questions_answered` int(11) DEFAULT NULL,
  `overall_score` decimal(5,2) DEFAULT NULL,
  `technical_score` decimal(5,2) DEFAULT NULL,
  `behavioral_score` decimal(5,2) DEFAULT NULL,
  `communication_score` decimal(5,2) DEFAULT NULL,
  `content_accuracy_score` decimal(5,2) DEFAULT NULL,
  `overall_rating` varchar(100) DEFAULT NULL,
  `analysis_type` varchar(100) DEFAULT NULL,
  `performance_data` json DEFAULT NULL,
  `session_id` varchar(255) DEFAULT NULL,
  `started_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `completed_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `session_id` (`session_id`),
  KEY `user_id` (`user_id`),
  KEY `role_id` (`role_id`),
  CONSTRAINT `interview_sessions_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `interview_sessions_ibfk_2` FOREIGN KEY (`role_id`) REFERENCES `roles` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

-- Dumping data for table `roles`

INSERT INTO `roles` (`id`, `role_name`, `description`, `created_at`) VALUES
(1, 'Frontend Developer', 'Develops user interfaces and client-side applications', '2025-11-11 14:54:24'),
(2, 'Backend Developer', 'Develops server-side logic and APIs', '2025-11-11 14:54:24'),
(3, 'Full Stack Developer', 'Works on both frontend and backend development', '2025-11-11 14:54:24'),
(4, 'Data Scientist', 'Analyzes data and builds predictive models', '2025-11-11 14:54:24'),
(5, 'DevOps Engineer', 'Manages infrastructure, deployment pipelines, and ensures reliable software delivery', '2025-11-11 14:54:24'),
(6, 'Mobile Developer', 'Creates mobile applications for iOS, Android, and cross-platform solutions', '2025-11-11 14:54:24'),
(7, 'QA Engineer', 'Tests software for quality assurance, creates test plans, and ensures product reliability', '2025-11-11 14:54:24'),
(8, 'Software Architect', 'Designs high-level software architecture and makes technical decisions for complex systems', '2025-11-11 14:54:24'),
(9, 'Machine Learning Engineer', 'Implements ML models in production, builds ML pipelines, and scales ML systems', '2025-11-11 14:54:24'),
(10, 'Cloud Engineer', 'Manages cloud infrastructure, implements cloud solutions, and ensures scalability', '2025-11-11 14:54:24'),
(11, 'Product Manager', 'Defines product strategy, requirements, and coordinates between technical and business teams', '2025-11-11 14:54:24'),
(12, 'Business Analyst', 'Analyzes business processes, requirements, and bridges gap between business and technical teams', '2025-11-11 14:54:24'),
(13, 'Cybersecurity Analyst', 'Protects systems from security threats, implements security measures, and monitors for vulnerabilities', '2025-11-11 14:54:24'),
(14, 'Database Administrator', 'Manages and maintains database systems, ensures performance and data integrity', '2025-11-11 14:54:24'),
(15, 'Financial Analyst', 'Analyzes financial data, creates models, and provides insights for investment and business decisions', '2025-11-11 14:54:24'),
(16, 'Sales Representative', 'Manages client relationships, drives revenue growth, and closes deals using consultative selling approaches', '2025-11-11 14:54:24'),
(17, 'Data Analyst', 'Interprets data and creates business reports and visualizations to support decision making', '2025-11-21 22:37:41');

-- --------------------------------------------------------

-- Dumping data for table `questions`

INSERT INTO `questions` (`id`, `role_id`, `difficulty`, `question`, `answer`, `created_at`) VALUES
(6, 1, 'advanced', 'What is the Virtual DOM and how does it improve performance?', 'Virtual DOM is a JavaScript representation of the actual DOM. It allows frameworks like React to efficiently update only changed elements instead of re-rendering the entire page.', '2025-11-11 14:54:24'),
(49, 1, 'advanced', 'Explain how JavaScript closures work and provide a practical example.', 'Closures allow inner functions to access variables from outer functions even after the outer function returns. Used for data privacy, module patterns, and callbacks.', '2025-11-16 21:14:33'),
(50, 1, 'advanced', 'What are Web Components and how do they work?', 'Web Components are reusable custom HTML elements using Custom Elements, Shadow DOM, and HTML Templates. They provide encapsulation and reusability across frameworks.', '2025-11-16 21:14:33'),
(4, 1, 'easy', 'What is the difference between HTML, CSS, and JavaScript?', 'HTML provides structure, CSS handles styling and layout, JavaScript adds interactivity and dynamic behavior to web pages.', '2025-11-11 14:54:24'),
(44, 1, 'easy', 'What is the box model in CSS?', 'The CSS box model describes how elements are structured with content, padding, border, and margin. It determines how much space an element takes up and how it''s positioned.', '2025-11-16 21:14:33'),
(45, 1, 'easy', 'What is the difference between let, const, and var in JavaScript?', 'var is function-scoped and hoisted, let is block-scoped and not hoisted, const is block-scoped, not hoisted, and cannot be reassigned after declaration.', '2025-11-16 21:14:33'),
(5, 1, 'intermediate', 'Explain the concept of responsive web design.', 'Responsive web design ensures websites work well on various devices and screen sizes using flexible layouts, media queries, and fluid grids.', '2025-11-11 14:54:24'),
(46, 1, 'intermediate', 'Explain event delegation in JavaScript.', 'Event delegation uses event bubbling to handle events at a parent element instead of individual child elements. This improves performance and handles dynamically added elements.', '2025-11-16 21:14:33'),
(47, 1, 'intermediate', 'What are CSS Grid and Flexbox, and when would you use each?', 'CSS Grid is for 2D layouts (rows and columns), ideal for complex page layouts. Flexbox is for 1D layouts (row or column), perfect for component alignment and distribution.', '2025-11-16 21:14:33'),
(48, 1, 'intermediate', 'What is the difference between == and === in JavaScript?', '== performs type coercion and compares values after conversion. === performs strict comparison without type coercion, comparing both value and type.', '2025-11-16 21:14:33'),
(3, 2, 'advanced', 'What are RESTful APIs and what are the key principles?', 'REST is an architectural style for web services. Key principles include: stateless communication, uniform interface using HTTP methods, resource-based URLs, representation through JSON/XML.', '2025-11-11 14:54:24'),
(56, 2, 'advanced', 'How would you implement caching in a web application?', 'Use multiple caching layers: browser cache, CDN, reverse proxy (nginx), application cache (Redis/Memcached), and database query cache. Choose based on data volatility and access patterns.', '2025-11-16 21:14:33'),
(57, 2, 'advanced', 'Explain microservices architecture and its trade-offs.', 'Microservices break applications into small, independent services. Benefits: scalability, technology diversity, fault isolation. Trade-offs: complexity, network overhead, data consistency challenges.', '2025-11-16 21:14:33'),
(51, 2, 'easy', 'What is an API and what does REST stand for?', 'API (Application Programming Interface) allows software components to communicate. REST (Representational State Transfer) is an architectural style for designing web APIs using HTTP methods.', '2025-11-16 21:14:33'),
(52, 2, 'easy', 'What is the difference between GET and POST HTTP methods?', 'GET retrieves data from the server, is idempotent, and has data in URL. POST sends data to the server, can modify state, and has data in the body.', '2025-11-16 21:14:33'),
(1, 2, 'intermediate', 'What is the difference between SQL and NoSQL databases?', 'SQL databases are relational, use structured schemas, and support ACID transactions. NoSQL databases are non-relational, have flexible schemas, and are designed for horizontal scaling.', '2025-11-11 14:54:24'),
(2, 2, 'intermediate', 'Explain the concept of database indexing and its impact on performance.', 'Database indexing creates data structures that improve query performance by providing faster data retrieval paths. Indexes speed up SELECT operations but slow down INSERT, UPDATE, and DELETE operations.', '2025-11-11 14:54:24'),
(53, 2, 'intermediate', 'Explain ACID properties in database transactions.', 'Atomicity (all or nothing), Consistency (data integrity), Isolation (concurrent transactions don''t interfere), Durability (committed changes persist).', '2025-11-16 21:14:33'),
(54, 2, 'intermediate', 'What is the difference between authentication and authorization?', 'Authentication verifies user identity (who you are), authorization determines what resources a user can access (what you can do).', '2025-11-16 21:14:33'),
(55, 2, 'intermediate', 'Explain database normalization and its benefits.', 'Normalization reduces data redundancy by organizing data into related tables. Benefits include reduced storage, improved data integrity, and easier maintenance.', '2025-11-16 21:14:33'),
(8, 3, 'advanced', 'Explain the process of deploying a full-stack application.', 'Deployment involves building the frontend, configuring the backend server, setting up databases, configuring reverse proxy, SSL certificates, and monitoring.', '2025-11-11 14:54:24'),
(63, 3, 'advanced', 'How would you optimize a web application for performance?', 'Frontend: minify/compress assets, lazy loading, caching, CDN. Backend: database optimization, caching layers, load balancing. Network: reduce HTTP requests, use HTTP/2.', '2025-11-16 21:14:33'),
(64, 3, 'advanced', 'Explain database connection pooling and its benefits.', 'Connection pooling maintains a pool of database connections that can be reused. Benefits: reduced connection overhead, better resource management, improved performance under load.', '2025-11-16 21:14:33'),
(65, 3, 'advanced', 'How would you implement authentication in a distributed system?', 'Use JWT tokens for stateless authentication, implement OAuth2/OIDC for third-party auth, consider session management across services, and implement proper token refresh mechanisms.', '2025-11-16 21:14:33'),
(58, 3, 'easy', 'What is the difference between client-side and server-side rendering?', 'Client-side rendering processes pages in the browser using JavaScript. Server-side rendering generates HTML on the server before sending to the client.', '2025-11-16 21:14:33'),
(59, 3, 'easy', 'What is JSON and why is it used in web development?', 'JSON (JavaScript Object Notation) is a lightweight data interchange format. It''s easy to read/write, language-independent, and widely used for API communication.', '2025-11-16 21:14:33'),
(7, 3, 'intermediate', 'How do you handle state management in a full-stack application?', 'State can be managed using frontend stores (Redux, Zustand), backend sessions, databases, and caching layers. Choose based on data scope and persistence needs.', '2025-11-11 14:54:24'),
(60, 3, 'intermediate', 'How do you handle CORS in web applications?', 'CORS (Cross-Origin Resource Sharing) is handled by setting proper headers on the server (Access-Control-Allow-Origin), using proxy servers, or JSONP for legacy support.', '2025-11-16 21:14:33'),
(61, 3, 'intermediate', 'Explain the MVC architecture pattern.', 'MVC separates application into Model (data/logic), View (user interface), and Controller (handles input, coordinates between Model and View). Promotes separation of concerns.', '2025-11-16 21:14:33'),
(62, 3, 'intermediate', 'What are WebSockets and when would you use them?', 'WebSockets provide full-duplex communication over a single TCP connection. Used for real-time applications like chat, gaming, live updates, and collaborative editing.', '2025-11-16 21:14:33'),
(71, 4, 'advanced', 'How would you handle missing data in a dataset?', 'Strategies: deletion (listwise/pairwise), imputation (mean/median/mode/KNN), advanced methods (MICE, matrix factorization), or model-based approaches. Choice depends on missingness pattern and amount.', '2025-11-16 21:14:33'),
(72, 4, 'advanced', 'Explain A/B testing and its statistical foundations.', 'A/B testing compares two versions to determine which performs better. Requires proper randomization, sufficient sample size, significance testing, and consideration of multiple testing problems.', '2025-11-16 21:14:33'),
(73, 4, 'advanced', 'What is dimensionality reduction and when would you use it?', 'Dimensionality reduction reduces feature count while preserving information. Methods: PCA, t-SNE, UMAP. Used for visualization, noise reduction, storage efficiency, and curse of dimensionality.', '2025-11-16 21:14:33'),
(9, 4, 'easy', 'What is the difference between supervised and unsupervised learning?', 'Supervised learning uses labeled data to train models for prediction/classification. Unsupervised learning finds patterns in unlabeled data through clustering or dimensionality reduction.', '2025-11-11 14:54:24'),
(66, 4, 'easy', 'What is the difference between correlation and causation?', 'Correlation indicates a statistical relationship between variables. Causation means one variable directly influences another. Correlation doesn''t imply causation.', '2025-11-16 21:14:33'),
(67, 4, 'easy', 'What are the main types of data visualization charts?', 'Bar charts (categorical data), line charts (trends over time), scatter plots (relationships), histograms (distributions), pie charts (proportions), heatmaps (correlations).', '2025-11-16 21:14:33'),
(10, 4, 'intermediate', 'Explain the concept of overfitting and how to prevent it.', 'Overfitting occurs when a model performs well on training data but poorly on new data. Prevention methods include cross-validation, regularization, early stopping, and more training data.', '2025-11-11 14:54:24'),
(68, 4, 'intermediate', 'Explain the difference between Type I and Type II errors in statistical testing.', 'Type I error (false positive): rejecting a true null hypothesis. Type II error (false negative): accepting a false null hypothesis. There''s a trade-off between the two.', '2025-11-16 21:14:33'),
(69, 4, 'intermediate', 'What is feature selection and why is it important?', 'Feature selection identifies the most relevant features for modeling. Benefits: reduced overfitting, improved performance, lower computational cost, better interpretability.', '2025-11-16 21:14:33'),
(70, 4, 'intermediate', 'Explain the concept of p-values in statistical testing.', 'P-value is the probability of obtaining results at least as extreme as observed, assuming null hypothesis is true. Lower p-values indicate stronger evidence against null hypothesis.', '2025-11-16 21:14:33'),
(12, 5, 'advanced', 'Explain CI/CD pipelines and their components.', 'CI/CD automates code integration and deployment. Components include version control, automated testing, build automation, deployment stages, and monitoring.', '2025-11-11 14:54:24'),
(79, 5, 'advanced', 'How would you implement a secure CI/CD pipeline?', 'Use secret management, code scanning, dependency checks, container scanning, signed commits, least privilege access, audit logging, and security gates at each stage.', '2025-11-16 21:14:33'),
(80, 5, 'advanced', 'Explain service mesh architecture and its benefits.', 'Service mesh provides communication infrastructure for microservices with features like traffic management, security, observability. Examples: Istio, Linkerd. Benefits: consistent networking, security policies, monitoring.', '2025-11-16 21:14:33'),
(81, 5, 'advanced', 'How would you design a disaster recovery strategy?', 'Define RTO/RPO requirements, implement backup strategies, use multiple availability zones/regions, automate failover processes, test regularly, and maintain documentation.', '2025-11-16 21:14:33'),
(74, 5, 'easy', 'What is version control and why is Git popular?', 'Version control tracks changes to code over time. Git is popular because it''s distributed, fast, has branching capabilities, and widespread adoption in the development community.', '2025-11-16 21:14:33'),
(75, 5, 'easy', 'What is the difference between containers and virtual machines?', 'Containers share the OS kernel and are lightweight. VMs include a full OS and are more isolated but resource-heavy. Containers start faster and use fewer resources.', '2025-11-16 21:14:33'),
(11, 5, 'intermediate', 'What is Infrastructure as Code (IaC) and its benefits?', 'IaC manages infrastructure through code files rather than manual processes. Benefits include version control, reproducibility, consistency, and automated deployments.', '2025-11-11 14:54:24'),
(76, 5, 'intermediate', 'Explain the concept of blue-green deployment.', 'Blue-green deployment maintains two identical production environments. Traffic switches from blue (current) to green (new version) instantly, enabling zero-downtime deployments and easy rollbacks.', '2025-11-16 21:14:33'),
(77, 5, 'intermediate', 'What is monitoring and alerting in DevOps?', 'Monitoring collects metrics and logs from systems. Alerting notifies teams of issues. Together they enable proactive issue resolution, performance optimization, and system reliability.', '2025-11-16 21:14:33'),
(78, 5, 'intermediate', 'Explain the concept of Infrastructure as Code (IaC) tools.', 'IaC manages infrastructure through code using tools like Terraform, CloudFormation, or Ansible. Benefits: version control, reproducibility, automation, and reduced manual errors.', '2025-11-16 21:14:33'),
(87, 6, 'advanced', 'How would you optimize mobile app performance?', 'Optimize images, use lazy loading, minimize network requests, implement efficient list rendering, manage memory carefully, use appropriate caching strategies, and profile regularly.', '2025-11-16 21:14:33'),
(88, 6, 'advanced', 'Explain mobile app security best practices.', 'Use HTTPS, implement certificate pinning, encrypt local data, secure API keys, validate input, implement biometric authentication, and follow platform security guidelines.', '2025-11-16 21:14:33'),
(89, 6, 'advanced', 'How would you implement deep linking in a mobile application?', 'Configure URL schemes/Universal Links, handle incoming URLs in app delegate/activity, parse parameters, navigate to appropriate screens, and ensure proper fallback handling.', '2025-11-16 21:14:33'),
(13, 6, 'easy', 'What are the differences between native and cross-platform mobile development?', 'Native development uses platform-specific languages (Swift/Kotlin) for better performance. Cross-platform uses shared code (React Native/Flutter) for faster development.', '2025-11-11 14:54:24'),
(82, 6, 'easy', 'What are the main mobile platforms and their programming languages?', 'iOS uses Swift/Objective-C, Android uses Java/Kotlin, cross-platform options include React Native (JavaScript), Flutter (Dart), and Xamarin (C#).', '2025-11-16 21:14:33'),
(83, 6, 'easy', 'What is the difference between native and hybrid mobile apps?', 'Native apps are built for specific platforms with platform-specific languages. Hybrid apps use web technologies wrapped in native containers, enabling cross-platform development.', '2025-11-16 21:14:33'),
(14, 6, 'intermediate', 'How do you handle different screen sizes in mobile apps?', 'Use responsive layouts, density-independent pixels, flexible UI components, and adaptive design patterns to support various screen sizes and orientations.', '2025-11-11 14:54:24'),
(84, 6, 'intermediate', 'Explain the mobile app lifecycle and state management.', 'Apps transition through states: not running, background, suspended, active. Proper state management saves/restores data, handles interruptions, and manages memory efficiently.', '2025-11-16 21:14:33'),
(85, 6, 'intermediate', 'How do you handle offline functionality in mobile apps?', 'Use local storage (SQLite, Core Data, Room), cache data, implement sync mechanisms, queue offline actions, and provide user feedback about connectivity status.', '2025-11-16 21:14:33'),
(86, 6, 'intermediate', 'What are push notifications and how do they work?', 'Push notifications send messages to users when the app isn''t active. They use platform-specific services (APNs for iOS, FCM for Android) and require user permission.', '2025-11-16 21:14:33'),
(95, 7, 'advanced', 'How would you implement test automation in a CI/CD pipeline?', 'Select appropriate tools, create maintainable test scripts, implement parallel execution, integrate with build systems, generate reports, and establish feedback loops.', '2025-11-16 21:14:33'),
(96, 7, 'advanced', 'Explain security testing methodologies and tools.', 'Include penetration testing, vulnerability scanning, authentication testing, authorization testing, SQL injection testing, XSS testing. Tools: OWASP ZAP, Burp Suite, Nessus.', '2025-11-16 21:14:33'),
(97, 7, 'advanced', 'How do you test microservices architecture?', 'Use contract testing, service virtualization, end-to-end testing, chaos engineering, test in isolation and integration, monitor service dependencies.', '2025-11-16 21:14:33'),
(15, 7, 'easy', 'What is the difference between manual and automated testing?', 'Manual testing is performed by humans interacting with the application. Automated testing uses scripts and tools to execute tests automatically, faster and more consistently.', '2025-11-11 14:54:24'),
(90, 7, 'easy', 'What are the different types of software testing?', 'Functional (unit, integration, system), non-functional (performance, security, usability), manual vs automated, black-box vs white-box, regression, acceptance testing.', '2025-11-16 21:14:33'),
(91, 7, 'easy', 'What is a bug report and what should it contain?', 'A bug report documents software defects. Should include: title, description, steps to reproduce, expected vs actual results, environment details, severity, and attachments.', '2025-11-16 21:14:33'),
(16, 7, 'intermediate', 'Explain the test pyramid concept.', 'The test pyramid suggests having many unit tests at the base, fewer integration tests in the middle, and minimal UI tests at the top for optimal test coverage and efficiency.', '2025-11-11 14:54:24'),
(92, 7, 'intermediate', 'Explain different test design techniques.', 'Equivalence partitioning, boundary value analysis, decision tables, state transition testing, use case testing, exploratory testing, and risk-based testing.', '2025-11-16 21:14:33'),
(93, 7, 'intermediate', 'What is performance testing and what metrics do you measure?', 'Performance testing evaluates system speed, stability, and scalability. Metrics: response time, throughput, CPU/memory usage, concurrent users, error rate.', '2025-11-16 21:14:33'),
(94, 7, 'intermediate', 'How do you create an effective test strategy?', 'Define scope, identify test types, determine entry/exit criteria, allocate resources, plan risk mitigation, establish metrics, and align with project requirements.', '2025-11-16 21:14:33'),
(103, 8, 'advanced', 'How would you design a system to handle 1 million concurrent users?', 'Use load balancers, horizontal scaling, caching layers, CDNs, database sharding, microservices, async processing, monitoring, and auto-scaling mechanisms.', '2025-11-16 21:14:33'),
(104, 8, 'advanced', 'Explain event-driven architecture and its trade-offs.', 'Event-driven architecture uses events to trigger and communicate between services. Benefits: loose coupling, scalability. Trade-offs: complexity, debugging difficulty, eventual consistency.', '2025-11-16 21:14:33'),
(105, 8, 'advanced', 'How do you make architectural decisions and document them?', 'Use Architecture Decision Records (ADRs), consider trade-offs, evaluate alternatives, involve stakeholders, document rationale, and review decisions regularly.', '2025-11-16 21:14:33'),
(106, 8, 'advanced', 'What is domain-driven design and how do you apply it?', 'DDD focuses on complex domains through collaboration between technical and domain experts. Key concepts: bounded contexts, aggregates, entities, value objects, domain services.', '2025-11-16 21:14:33'),
(107, 8, 'advanced', 'How would you migrate from monolith to microservices?', 'Start with strangler fig pattern, identify bounded contexts, extract services gradually, implement proper communication patterns, ensure data consistency, and monitor throughout.', '2025-11-16 21:14:33'),
(98, 8, 'easy', 'What is software architecture and why is it important?', 'Software architecture defines the high-level structure, components, and relationships in a system. It''s important for scalability, maintainability, performance, and team coordination.', '2025-11-16 21:14:33'),
(99, 8, 'easy', 'What are the main architectural patterns?', 'Layered (MVC), microservices, monolithic, event-driven, service-oriented (SOA), hexagonal, clean architecture, and serverless architectures.', '2025-11-16 21:14:33'),
(100, 8, 'intermediate', 'Explain the difference between scalability and performance.', 'Performance measures how fast a system responds under current load. Scalability measures how performance changes as load increases. A system can be fast but not scalable.', '2025-11-16 21:14:33'),
(101, 8, 'intermediate', 'What are non-functional requirements and why do they matter?', 'Non-functional requirements specify system qualities: performance, security, scalability, reliability, usability. They''re crucial for user satisfaction and system success.', '2025-11-16 21:14:33'),
(102, 8, 'intermediate', 'Explain the CAP theorem and its implications.', 'CAP theorem states distributed systems can guarantee only 2 of 3: Consistency, Availability, Partition tolerance. This guides architectural decisions for distributed systems.', '2025-11-16 21:14:33'),
(22, 9, 'advanced', 'Explain gradient descent and its variants.', 'Gradient descent optimizes model parameters by iteratively moving in the direction of steepest descent. Variants include SGD (stochastic), mini-batch, momentum, Adam, and AdaGrad.', '2025-11-11 14:56:06'),
(23, 9, 'advanced', 'What are neural networks and how do they learn?', 'Neural networks are inspired by biological neurons, with layers of nodes connected by weighted edges. They learn through backpropagation, adjusting weights based on prediction errors.', '2025-11-11 14:56:06'),
(24, 9, 'advanced', 'Explain the concept of regularization in machine learning.', 'Regularization prevents overfitting by adding penalty terms to the loss function. Common types: L1 (Lasso), L2 (Ridge), dropout, early stopping, and data augmentation.', '2025-11-11 14:56:06'),
(36, 9, 'advanced', 'Explain different optimization algorithms used in machine learning.', 'Gradient Descent updates parameters in direction of steepest descent. SGD uses mini-batches for efficiency. Adam adapts learning rates per parameter using momentum and RMSprop. AdaGrad adapts learning rates based on historical gradients. Each has trade-offs in convergence speed and stability.', '2025-11-13 20:11:11'),
(37, 9, 'advanced', 'What are the challenges in deploying machine learning models to production?', 'Challenges include: model versioning and rollback, handling data drift, ensuring scalability and latency requirements, monitoring model performance, A/B testing, managing dependencies, security considerations, and maintaining reproducibility across environments.', '2025-11-13 20:11:11'),
(38, 9, 'advanced', 'Explain the bias-variance decomposition and its implications.', 'Bias is error from overly simplistic assumptions (underfitting). Variance is error from sensitivity to small fluctuations (overfitting). Total error = bias² + variance + irreducible error. Goal is to minimize total error by balancing bias-variance trade-off through model complexity tuning.', '2025-11-13 20:11:11'),
(39, 9, 'advanced', 'How do you handle imbalanced datasets in classification problems?', 'Techniques include: resampling (SMOTE, undersampling), cost-sensitive learning, ensemble methods, different evaluation metrics (F1, ROC-AUC), threshold tuning, and anomaly detection approaches. Choice depends on domain requirements and computational constraints.', '2025-11-13 20:11:11'),
(40, 9, 'advanced', 'What is transfer learning and when would you use it?', 'Transfer learning leverages pre-trained models on similar tasks to improve performance on new tasks with limited data. Common in deep learning with models like ResNet, BERT. Benefits: faster training, better performance with small datasets, reduced computational requirements.', '2025-11-13 20:11:11'),
(41, 9, 'advanced', 'Explain hyperparameter tuning techniques and their trade-offs.', 'Grid search exhaustively tests parameter combinations (slow but thorough). Random search samples randomly (more efficient). Bayesian optimization uses probabilistic models to guide search. Hyperband uses early stopping. Trade-offs involve computational cost vs. finding optimal parameters.', '2025-11-13 20:11:11'),
(42, 9, 'advanced', 'What is model interpretability and why is it important?', 'Model interpretability explains how models make decisions. Importance: regulatory compliance, debugging, trust, fairness auditing. Techniques include LIME, SHAP, feature importance, attention mechanisms, and inherently interpretable models like decision trees.', '2025-11-13 20:11:11'),
(43, 9, 'advanced', 'How do you detect and handle data drift in production ML systems?', 'Data drift occurs when input data distribution changes over time. Detection: statistical tests (KS test), monitoring feature distributions, performance degradation tracking. Solutions: model retraining, online learning, ensemble methods, drift-aware algorithms.', '2025-11-13 20:11:11'),
(17, 9, 'easy', 'What is the difference between supervised and unsupervised learning?', 'Supervised learning uses labeled data to train models for prediction/classification. Unsupervised learning finds patterns in unlabeled data through clustering or dimensionality reduction.', '2025-11-11 14:56:06'),
(18, 9, 'easy', 'Explain what overfitting means in machine learning.', 'Overfitting occurs when a model performs well on training data but poorly on new, unseen data. The model has memorized the training data rather than learning generalizable patterns.', '2025-11-11 14:56:06'),
(25, 9, 'easy', 'What is the difference between artificial intelligence, machine learning, and deep learning?', 'AI is the broader concept of machines mimicking human intelligence. Machine Learning is a subset of AI where algorithms learn patterns from data. Deep Learning is a subset of ML using neural networks with multiple layers to model complex patterns.', '2025-11-13 20:11:11'),
(26, 9, 'easy', 'Explain the difference between classification and regression problems.', 'Classification predicts discrete categories or classes (spam vs. not spam, dog vs. cat). Regression predicts continuous numerical values (house prices, temperature). Classification outputs probabilities or labels, regression outputs numerical values.', '2025-11-13 20:11:11'),
(27, 9, 'easy', 'What is training data and how is it used?', 'Training data is the dataset used to teach a machine learning model. It contains input features and known correct outputs (labels). The algorithm learns patterns from this data to make predictions on new, unseen data.', '2025-11-13 20:11:11'),
(28, 9, 'easy', 'What is the purpose of splitting data into training and testing sets?', 'Data splitting prevents overfitting and provides unbiased evaluation. Training set teaches the model, testing set evaluates performance on unseen data. This ensures the model generalizes well beyond the training examples.', '2025-11-13 20:11:11'),
(29, 9, 'easy', 'What are features in machine learning?', 'Features are individual measurable properties or characteristics of observed phenomena. They are the input variables used by algorithms to make predictions. Good feature selection is crucial for model performance.', '2025-11-13 20:11:11'),
(19, 9, 'intermediate', 'What are the main steps in a typical machine learning pipeline?', 'Data collection → Data preprocessing → Feature engineering → Model selection → Training → Validation → Testing → Deployment → Monitoring', '2025-11-11 14:56:06'),
(20, 9, 'intermediate', 'Explain the bias-variance tradeoff.', 'Bias is error from overly simplistic assumptions. Variance is error from sensitivity to small fluctuations. High bias = underfitting, high variance = overfitting. Goal is to minimize both.', '2025-11-11 14:56:06'),
(21, 9, 'intermediate', 'What is cross-validation and why is it important?', 'Cross-validation splits data into k folds, trains on k-1 folds and tests on remaining fold, repeating k times. It provides better estimate of model performance and reduces overfitting.', '2025-11-11 14:56:06'),
(30, 9, 'intermediate', 'Explain different types of machine learning: supervised, unsupervised, and reinforcement learning.', 'Supervised learning uses labeled data for prediction (classification/regression). Unsupervised learning finds hidden patterns in unlabeled data (clustering/dimensionality reduction). Reinforcement learning learns through interaction with environment using rewards and penalties.', '2025-11-13 20:11:11'),
(31, 9, 'intermediate', 'What is feature engineering and why is it important?', 'Feature engineering involves creating, transforming, and selecting features to improve model performance. Techniques include normalization, encoding categorical variables, creating interaction terms, polynomial features, and dimensionality reduction. Good features are often more important than complex algorithms.', '2025-11-13 20:11:11'),
(32, 9, 'intermediate', 'Describe common evaluation metrics for classification models.', 'Accuracy measures overall correctness. Precision is true positives / (true positives + false positives). Recall is true positives / (true positives + false negatives). F1-score balances precision and recall. ROC-AUC measures classifier performance across thresholds.', '2025-11-13 20:11:11'),
(33, 9, 'intermediate', 'What is ensemble learning and what are its benefits?', 'Ensemble learning combines multiple models to improve performance. Methods include bagging (Random Forest), boosting (AdaBoost, XGBoost), and voting. Benefits: reduced variance, improved accuracy, better generalization, and increased robustness to outliers.', '2025-11-13 20:11:11'),
(34, 9, 'intermediate', 'Explain the curse of dimensionality and its impact on ML.', 'The curse of dimensionality refers to problems that arise when working with high-dimensional data. Issues include: sparse data, increased computational complexity, difficulty visualizing data, and reduced effectiveness of distance-based algorithms. Solutions include dimensionality reduction and feature selection.', '2025-11-13 20:11:11'),
(35, 9, 'intermediate', 'What is the difference between bagging and boosting?', 'Bagging trains multiple models in parallel on different subsets of data, then averages predictions (reduces variance). Boosting trains models sequentially, each correcting errors of previous models (reduces bias). Examples: Random Forest (bagging), AdaBoost/XGBoost (boosting).', '2025-11-13 20:11:11'),
(113, 10, 'advanced', 'How would you design a multi-region cloud architecture?', 'Use load balancers, database replication, CDNs, disaster recovery planning, data synchronization strategies, latency optimization, and compliance considerations.', '2025-11-16 21:14:33'),
(114, 10, 'advanced', 'Explain cloud cost optimization strategies.', 'Right-sizing instances, reserved instances, spot instances, auto-scaling, storage optimization, monitoring usage, eliminating waste, using cost allocation tags.', '2025-11-16 21:14:33'),
(115, 10, 'advanced', 'What is serverless computing and when would you use it?', 'Serverless runs code without managing servers. Use for event-driven applications, microservices, API backends, data processing. Benefits: automatic scaling, pay-per-use, reduced ops.', '2025-11-16 21:14:33'),
(116, 10, 'advanced', 'How do you implement disaster recovery in the cloud?', 'Define RTO/RPO, use multiple regions, backup strategies, database replication, automated failover, regular testing, documentation, and monitoring.', '2025-11-16 21:14:33'),
(117, 10, 'advanced', 'Explain container orchestration in cloud environments.', 'Container orchestration manages containerized applications using platforms like Kubernetes, ECS, AKS. Handles deployment, scaling, networking, service discovery, and load balancing.', '2025-11-16 21:14:33'),
(108, 10, 'easy', 'What is cloud computing and what are its main service models?', 'Cloud computing delivers computing services over the internet. Service models: IaaS (infrastructure), PaaS (platform), SaaS (software). Deployment models: public, private, hybrid.', '2025-11-16 21:14:33'),
(109, 10, 'easy', 'What are the main benefits of using cloud services?', 'Cost efficiency, scalability, flexibility, reliability, security, global reach, automatic updates, and reduced IT management overhead.', '2025-11-16 21:14:33'),
(110, 10, 'intermediate', 'Explain the difference between horizontal and vertical scaling in the cloud.', 'Horizontal scaling adds more instances (scale out). Vertical scaling increases instance size (scale up). Horizontal scaling provides better fault tolerance and unlimited scaling potential.', '2025-11-16 21:14:33'),
(111, 10, 'intermediate', 'What is Infrastructure as Code (IaC) in cloud computing?', 'IaC manages cloud infrastructure through machine-readable files rather than manual processes. Tools include Terraform, CloudFormation. Benefits: version control, reproducibility, automation.', '2025-11-16 21:14:33'),
(112, 10, 'intermediate', 'How do you implement security in cloud environments?', 'Use shared responsibility model, implement IAM policies, network security groups, encryption at rest/transit, monitor with cloud security tools, regular audits.', '2025-11-16 21:14:33'),
(123, 11, 'advanced', 'How would you launch a new product in the market?', 'Market research, MVP development, beta testing, go-to-market strategy, pricing strategy, marketing campaigns, sales enablement, metrics tracking, and iterative improvement.', '2025-11-16 21:14:33'),
(124, 11, 'advanced', 'How do you work with engineering teams to estimate and plan sprints?', 'Collaborate on story pointing, understand technical constraints, break down epics into stories, participate in sprint planning, manage scope creep, and communicate trade-offs.', '2025-11-16 21:14:33'),
(125, 11, 'advanced', 'How would you handle conflicting stakeholder requirements?', 'Understand underlying needs, facilitate discussions, use data to support decisions, communicate trade-offs clearly, find compromises, and align on shared goals.', '2025-11-16 21:14:33'),
(126, 11, 'advanced', 'Explain how you would build and manage a product roadmap.', 'Define vision and strategy, gather input from stakeholders, prioritize initiatives, consider dependencies, communicate timeline and rationale, review regularly, adapt based on feedback.', '2025-11-16 21:14:33'),
(127, 11, 'advanced', 'How do you measure and improve user experience?', 'User research, usability testing, analytics, heatmaps, A/B testing, feedback collection, journey mapping, persona development, and iterative design improvements.', '2025-11-16 21:14:33'),
(118, 11, 'easy', 'What is the role of a Product Manager?', 'Product Managers define product vision, strategy, and roadmap. They work with engineering, design, sales, and marketing to deliver products that meet customer needs and business goals.', '2025-11-16 21:14:33'),
(119, 11, 'easy', 'What is a user story and how do you write one?', 'User story describes functionality from user perspective: ''As a [user], I want [goal] so that [reason]''. Includes acceptance criteria and enables team to understand user needs.', '2025-11-16 21:14:33'),
(120, 11, 'intermediate', 'How do you prioritize product features?', 'Use frameworks like RICE (Reach, Impact, Confidence, Effort), MoSCoW, Kano model. Consider business value, user impact, technical feasibility, and strategic alignment.', '2025-11-16 21:14:33'),
(121, 11, 'intermediate', 'What metrics do you use to measure product success?', 'User engagement, retention, conversion rates, revenue, customer satisfaction (NPS), DAU/MAU, feature adoption, time-to-value, and business KPIs.', '2025-11-16 21:14:33'),
(122, 11, 'intermediate', 'How do you conduct market research and competitive analysis?', 'User interviews, surveys, analytics data, market sizing, competitor feature analysis, pricing research, industry reports, and customer feedback analysis.', '2025-11-16 21:14:33'),
(133, 12, 'advanced', 'How would you conduct a cost-benefit analysis for a project?', 'Identify all costs (development, implementation, maintenance), quantify benefits (efficiency gains, revenue increase), calculate ROI, NPV, payback period, consider risks.', '2025-11-16 21:14:33'),
(134, 12, 'advanced', 'Explain different techniques for requirement elicitation.', 'Interviews, workshops, brainstorming, observation, prototyping, surveys, document analysis, focus groups, JAD sessions, and ethnographic studies.', '2025-11-16 21:14:33'),
(135, 12, 'advanced', 'How do you handle scope creep in projects?', 'Clear requirements documentation, change control process, stakeholder communication, impact analysis for changes, regular reviews, and maintaining project boundaries.', '2025-11-16 21:14:33'),
(136, 12, 'advanced', 'How would you approach digital transformation in an organization?', 'Assess current state, define target state, identify gaps, prioritize initiatives, consider change management, ensure stakeholder buy-in, plan implementation phases.', '2025-11-16 21:14:33'),
(137, 12, 'advanced', 'How do you validate and verify business requirements?', 'Requirements reviews, prototyping, acceptance criteria definition, traceability matrices, testing scenarios, stakeholder sign-offs, and user acceptance testing.', '2025-11-16 21:14:33'),
(128, 12, 'easy', 'What is the role of a Business Analyst?', 'Business Analysts bridge business and IT by analyzing processes, gathering requirements, identifying improvements, and ensuring solutions meet business needs.', '2025-11-16 21:14:33'),
(129, 12, 'easy', 'What are functional and non-functional requirements?', 'Functional requirements define what the system should do (features, functions). Non-functional requirements define how it should perform (performance, security, usability).', '2025-11-16 21:14:33'),
(130, 12, 'intermediate', 'How do you gather and document business requirements?', 'Stakeholder interviews, workshops, surveys, observation, document analysis. Document using user stories, use cases, process flows, and requirements matrices.', '2025-11-16 21:14:33'),
(131, 12, 'intermediate', 'What is process mapping and why is it important?', 'Process mapping visualizes business workflows to identify inefficiencies, redundancies, and improvement opportunities. Uses flowcharts, swimlane diagrams, value stream maps.', '2025-11-16 21:14:33'),
(132, 12, 'intermediate', 'How do you perform stakeholder analysis?', 'Identify all stakeholders, assess their influence and interest, understand their needs and concerns, develop engagement strategies, and manage communication effectively.', '2025-11-16 21:14:33'),
(143, 13, 'advanced', 'How would you respond to a security incident?', 'Follow incident response plan: preparation, identification, containment, eradication, recovery, lessons learned. Preserve evidence, communicate appropriately, document everything.', '2025-11-16 21:14:33'),
(144, 13, 'advanced', 'Explain penetration testing and its methodologies.', 'Pen testing simulates cyberattacks to find vulnerabilities. Methodologies: OWASP, NIST, PTES. Phases: planning, reconnaissance, scanning, exploitation, reporting.', '2025-11-16 21:14:33'),
(145, 13, 'advanced', 'How do you implement security in a DevOps environment?', 'DevSecOps integrates security throughout development. Use security scanning in CI/CD, infrastructure as code, automated security testing, security training, threat modeling.', '2025-11-16 21:14:33'),
(146, 13, 'advanced', 'What is zero trust architecture and how do you implement it?', 'Zero trust assumes no implicit trust, verifies every transaction. Implement through identity verification, device compliance, network segmentation, continuous monitoring.', '2025-11-16 21:14:33'),
(147, 13, 'advanced', 'How would you design a comprehensive security monitoring strategy?', 'Deploy SIEM/SOAR, implement log management, use threat intelligence, establish baselines, create detection rules, automate responses, train SOC analysts.', '2025-11-16 21:14:33'),
(138, 13, 'easy', 'What is cybersecurity and why is it important?', 'Cybersecurity protects digital systems, networks, and data from cyber threats. It''s important to prevent data breaches, financial losses, and maintain business continuity and trust.', '2025-11-16 21:14:33'),
(139, 13, 'easy', 'What are the main types of cyber threats?', 'Malware, phishing, ransomware, DDoS attacks, insider threats, social engineering, SQL injection, cross-site scripting (XSS), and advanced persistent threats (APTs).', '2025-11-16 21:14:33'),
(140, 13, 'intermediate', 'Explain the CIA triad in cybersecurity.', 'Confidentiality (protecting data from unauthorized access), Integrity (ensuring data accuracy and completeness), Availability (ensuring systems are accessible when needed).', '2025-11-16 21:14:33'),
(141, 13, 'intermediate', 'What is multi-factor authentication and why is it important?', 'MFA requires multiple verification factors (something you know/have/are). It significantly reduces security risks by adding layers beyond just passwords.', '2025-11-16 21:14:33'),
(142, 13, 'intermediate', 'How do you perform a security risk assessment?', 'Identify assets, threats, and vulnerabilities. Assess likelihood and impact. Calculate risk levels. Develop mitigation strategies. Document findings and recommendations.', '2025-11-16 21:14:33'),
(153, 14, 'advanced', 'How would you optimize a slow-performing database query?', 'Analyze execution plan, check indexes, optimize WHERE clauses, avoid SELECT *, consider query rewriting, partitioning, caching, and hardware improvements.', '2025-11-16 21:14:33'),
(154, 14, 'advanced', 'Explain database sharding and its implementation strategies.', 'Sharding distributes data across multiple databases. Strategies: horizontal (by rows), vertical (by columns), range-based, hash-based. Challenges: cross-shard queries, rebalancing.', '2025-11-16 21:14:33'),
(155, 14, 'advanced', 'How do you implement database security?', 'Use authentication, authorization, encryption at rest/transit, audit logging, network security, regular patching, principle of least privilege, and data masking.', '2025-11-16 21:14:33'),
(156, 14, 'advanced', 'How would you design a disaster recovery plan for databases?', 'Define RPO/RTO, implement backup strategies, use replication, test recovery procedures regularly, document processes, consider geographic distribution.', '2025-11-16 21:14:33'),
(157, 14, 'advanced', 'Explain database transaction management and ACID properties.', 'Transactions ensure data consistency through ACID: Atomicity (all or nothing), Consistency (valid state), Isolation (concurrent safety), Durability (persistence).', '2025-11-16 21:14:33'),
(148, 14, 'easy', 'What is a database and what are the main types?', 'A database stores and organizes data. Main types: relational (SQL), NoSQL (document, key-value, column-family, graph), in-memory, and distributed databases.', '2025-11-16 21:14:33'),
(149, 14, 'easy', 'What is database backup and why is it important?', 'Database backup creates copies of data for protection against loss. It''s crucial for disaster recovery, business continuity, and protecting against hardware failures or corruption.', '2025-11-16 21:14:33'),
(150, 14, 'intermediate', 'Explain database indexing and its impact on performance.', 'Indexes create data structures for faster data retrieval. They speed up SELECT queries but slow down INSERT/UPDATE/DELETE operations and require additional storage.', '2025-11-16 21:14:33'),
(151, 14, 'intermediate', 'What is database replication and what are its types?', 'Replication copies data across multiple database servers. Types: master-slave, master-master, synchronous, asynchronous. Benefits: high availability, load distribution, disaster recovery.', '2025-11-16 21:14:33'),
(152, 14, 'intermediate', 'How do you monitor database performance?', 'Monitor query execution time, resource utilization (CPU, memory, I/O), connection counts, lock waits, index usage, and storage growth using database-specific tools.', '2025-11-16 21:14:33'),
(163, 15, 'advanced', 'How would you build a comprehensive financial model?', 'Start with revenue drivers, build income statement, balance sheet, cash flow statement, link statements, add scenarios, perform sensitivity analysis, document assumptions.', '2025-11-16 21:14:33'),
(164, 15, 'advanced', 'Explain risk assessment and management in financial analysis.', 'Identify risks (market, credit, operational), quantify impact and probability, use risk metrics (VaR, beta), implement mitigation strategies, monitor continuously.', '2025-11-16 21:14:33'),
(165, 15, 'advanced', 'How do you evaluate investment opportunities?', 'Calculate NPV, IRR, payback period, assess risks, compare alternatives, consider strategic fit, perform sensitivity analysis, make recommendations with supporting rationale.', '2025-11-16 21:14:33'),
(166, 15, 'advanced', 'What is portfolio theory and how do you apply it?', 'Portfolio theory optimizes risk-return trade-offs through diversification. Apply by analyzing correlations, calculating efficient frontier, considering investor risk tolerance.', '2025-11-16 21:14:33'),
(167, 15, 'advanced', 'How would you conduct a merger and acquisition analysis?', 'Evaluate strategic rationale, perform due diligence, value target company, assess synergies, analyze financing options, consider integration risks, recommend deal structure.', '2025-11-16 21:14:33'),
(158, 15, 'easy', 'What is financial analysis and what are its main purposes?', 'Financial analysis evaluates business performance and financial health using financial data. Purposes: investment decisions, creditworthiness, performance evaluation, strategic planning.', '2025-11-16 21:14:33'),
(159, 15, 'easy', 'What are the main financial statements?', 'Income Statement (revenues and expenses), Balance Sheet (assets, liabilities, equity), Cash Flow Statement (cash inflows and outflows), Statement of Equity.', '2025-11-16 21:14:33'),
(160, 15, 'intermediate', 'Explain different financial ratios and their significance.', 'Liquidity ratios (current, quick), profitability ratios (ROE, ROA), leverage ratios (debt-to-equity), efficiency ratios (inventory turnover), market ratios (P/E ratio).', '2025-11-16 21:14:33'),
(161, 15, 'intermediate', 'What is DCF analysis and how is it used?', 'Discounted Cash Flow analysis values investments by projecting future cash flows and discounting them to present value using appropriate discount rate. Used for valuation and investment decisions.', '2025-11-16 21:14:33'),
(162, 15, 'intermediate', 'How do you perform financial forecasting?', 'Use historical data, identify trends, consider external factors, apply forecasting methods (time series, regression), create scenarios, validate assumptions, update regularly.', '2025-11-16 21:14:33'),
(173, 16, 'advanced', 'How would you develop and execute a territory sales plan?', 'Analyze territory, segment customers, set targets, prioritize accounts, create call plans, develop relationships, track metrics, adjust strategy based on results.', '2025-11-16 21:14:33'),
(174, 16, 'advanced', 'How do you build and maintain long-term customer relationships?', 'Understand customer business, provide ongoing value, regular communication, account planning, cross-selling opportunities, customer success focus, trust building.', '2025-11-16 21:14:33'),
(175, 16, 'advanced', 'What sales metrics do you track and why?', 'Activity metrics (calls, meetings), pipeline metrics (conversion rates, velocity), outcome metrics (revenue, deal size), customer metrics (satisfaction, retention).', '2025-11-16 21:14:33'),
(176, 16, 'advanced', 'How would you approach selling to C-level executives?', 'Research thoroughly, focus on business impact, speak their language, be concise, prepare for tough questions, demonstrate ROI, understand their priorities.', '2025-11-16 21:14:33'),
(177, 16, 'advanced', 'How do you manage complex sales cycles with multiple stakeholders?', 'Map stakeholders, understand decision process, tailor messaging per stakeholder, build champions, manage timeline, coordinate team selling, maintain momentum.', '2025-11-16 21:14:33'),
(186, 16, 'advanced', 'How would you turn around an underperforming sales territory?', 'Analyze current performance data, identify root causes, develop action plan, set realistic goals, implement new strategies, coach team members, and track progress regularly.', '2025-11-22 02:37:45'),
(187, 16, 'advanced', 'Describe your approach to consultative selling in complex B2B environments.', 'Focus on discovery phase, ask strategic questions, understand buying committee, map decision-making process, present tailored solutions, and manage long sales cycles.', '2025-11-22 02:37:45'),
(188, 16, 'advanced', 'How do you handle competing priorities when managing multiple large accounts?', 'Use account planning frameworks, assess revenue potential, understand urgency levels, allocate time based on opportunity size, and maintain clear communication.', '2025-11-22 02:37:45'),
(189, 16, 'advanced', 'What is your strategy for penetrating new markets or industries?', 'Research market dynamics, identify key players, understand industry challenges, develop targeted messaging, build strategic partnerships, and create go-to-market plan.', '2025-11-22 02:37:45'),
(168, 16, 'easy', 'What are the key stages of the sales process?', 'Prospecting, qualification, needs analysis, presentation, handling objections, closing, follow-up. Each stage moves prospects closer to purchase decision.', '2025-11-16 21:14:33'),
(169, 16, 'easy', 'What is the difference between features and benefits in selling?', 'Features are product characteristics (what it is), benefits are value to customer (what it does for them). Effective selling focuses on benefits that solve customer problems.', '2025-11-16 21:14:33'),
(178, 16, 'easy', 'Tell me about yourself and your interest in sales.', 'Focus on relevant experience, passion for helping customers, achieving targets, and building relationships. Highlight transferable skills and motivation.', '2025-11-22 02:37:45'),
(179, 16, 'easy', 'What qualities make a successful salesperson?', 'Strong communication, active listening, persistence, empathy, resilience, adaptability, goal-oriented mindset, and ability to build trust with customers.', '2025-11-22 02:37:45'),
(180, 16, 'easy', 'How do you stay motivated when facing rejection?', 'View rejection as part of the process, learn from feedback, focus on numbers game, celebrate small wins, maintain positive attitude, and remember long-term goals.', '2025-11-22 02:37:45'),
(181, 16, 'easy', 'Describe your approach to building customer relationships.', 'Focus on understanding needs, providing value, regular follow-up, being responsive, maintaining integrity, and developing trust through consistent delivery.', '2025-11-22 02:37:45'),
(170, 16, 'intermediate', 'How do you qualify potential customers?', 'Use frameworks like BANT (Budget, Authority, Need, Timeline) or MEDDIC. Assess fit, decision-making process, pain points, and purchasing timeline.', '2025-11-16 21:14:33'),
(171, 16, 'intermediate', 'What are different sales methodologies?', 'Consultative selling, solution selling, challenger sale, SPIN selling, value selling. Each focuses on understanding customer needs and providing tailored solutions.', '2025-11-16 21:14:33'),
(172, 16, 'intermediate', 'How do you handle customer objections effectively?', 'Listen actively, acknowledge concerns, ask clarifying questions, provide evidence-based responses, confirm resolution, continue with sales process.', '2025-11-16 21:14:33'),
(182, 16, 'intermediate', 'Walk me through how you would handle a price objection.', 'Acknowledge concern, understand underlying issue, demonstrate value proposition, compare total cost of ownership, offer alternatives, and focus on ROI benefits.', '2025-11-22 02:37:45'),
(183, 16, 'intermediate', 'How do you prioritize your sales activities and manage your pipeline?', 'Use CRM effectively, qualify prospects properly, focus on high-value opportunities, maintain regular follow-up schedule, and track key metrics like conversion rates.', '2025-11-22 02:37:45'),
(184, 16, 'intermediate', 'Describe a time when you had to sell to a difficult customer. How did you handle it?', 'Use STAR method: situation, task, action, result. Focus on patience, active listening, finding common ground, addressing concerns, and achieving positive outcome.', '2025-11-22 02:37:45'),
(185, 16, 'intermediate', 'How do you research prospects before making a sales call?', 'Review company website, social media, news articles, LinkedIn profiles, industry reports, check for mutual connections, and understand pain points.', '2025-11-22 02:37:45'),
(200, 17, 'advanced', 'Explain the bias-variance tradeoff in machine learning', 'Bias is error from oversimplifying assumptions, variance is error from sensitivity to small data fluctuations. High bias leads to underfitting, high variance to overfitting. Goal is finding optimal balance.', '2025-11-21 22:37:41'),
(201, 17, 'advanced', 'What is the Central Limit Theorem and why is it important?', 'CLT states that sample means of sufficiently large samples approximate normal distribution regardless of original population distribution. It enables statistical inference and confidence interval construction.', '2025-11-21 22:37:41'),
(202, 17, 'advanced', 'How would you handle missing data in a dataset?', 'Methods include: deletion (listwise/pairwise), imputation (mean/median/mode), advanced imputation (KNN, regression), or using algorithms that handle missing values. Choice depends on missing pattern and amount.', '2025-11-21 22:37:41'),
(203, 17, 'advanced', 'Explain feature engineering and its importance', 'Feature engineering creates new variables from existing data to improve model performance. Techniques include scaling, encoding categorical variables, creating interaction terms, polynomial features, and domain-specific transformations.', '2025-11-21 22:37:41'),
(204, 17, 'advanced', 'What are the assumptions of linear regression?', 'Key assumptions: 1) Linear relationship, 2) Independence of observations, 3) Homoscedasticity (constant variance), 4) Normality of residuals, 5) No multicollinearity. Violations affect model validity and predictions.', '2025-11-21 22:37:41'),
(190, 17, 'easy', 'What is the difference between mean, median, and mode?', 'Mean is the average of all values, median is the middle value when data is sorted, and mode is the most frequently occurring value. Each measure provides different insights into data distribution.', '2025-11-21 22:37:41'),
(191, 17, 'easy', 'What are the different types of data?', 'Data types include: Quantitative (numerical) - continuous and discrete; Qualitative (categorical) - nominal and ordinal. Understanding data types helps choose appropriate analysis methods.', '2025-11-21 22:37:41'),
(192, 17, 'easy', 'What is data cleaning and why is it important?', 'Data cleaning involves identifying and correcting errors, inconsistencies, and missing values in datasets. It''s crucial because poor data quality leads to inaccurate analysis and wrong business decisions.', '2025-11-21 22:37:41'),
(193, 17, 'easy', 'What is the difference between a bar chart and a histogram?', 'Bar charts display categorical data with gaps between bars, while histograms show continuous numerical data distribution with adjacent bars. Histograms reveal data patterns and frequency distributions.', '2025-11-21 22:37:41'),
(194, 17, 'easy', 'What is a pivot table and when would you use it?', 'A pivot table summarizes and reorganizes data from larger datasets. Use it to quickly analyze data by different categories, calculate totals/averages, and identify patterns without complex formulas.', '2025-11-21 22:37:41'),
(195, 17, 'intermediate', 'Explain the concept of correlation vs causation', 'Correlation measures the strength of relationship between variables, while causation means one variable directly causes change in another. Correlation doesn''t imply causation - external factors may influence both variables.', '2025-11-21 22:37:41'),
(196, 17, 'intermediate', 'What is hypothesis testing and how do you perform it?', 'Hypothesis testing evaluates assumptions about population parameters. Steps: 1) Define null/alternative hypotheses, 2) Choose significance level, 3) Calculate test statistic, 4) Compare to critical value, 5) Make conclusion.', '2025-11-21 22:37:41'),
(197, 17, 'intermediate', 'What are the different types of sampling methods?', 'Sampling methods include: Simple random (every element equal chance), Stratified (divide into groups), Systematic (every nth element), Cluster (random groups), and Convenience (easily accessible).', '2025-11-21 22:37:41'),
(198, 17, 'intermediate', 'What is the difference between supervised and unsupervised learning?', 'Supervised learning uses labeled training data to predict outcomes (classification/regression). Unsupervised learning finds patterns in unlabeled data (clustering/association rules).', '2025-11-21 22:37:41'),
(199, 17, 'intermediate', 'Explain what a p-value represents', 'P-value is the probability of obtaining test results at least as extreme as observed, assuming null hypothesis is true. Lower p-values (typically <0.05) suggest stronger evidence against null hypothesis.', '2025-11-21 22:37:41');

-- --------------------------------------------------------

-- Dumping data for table `users`

INSERT INTO `users` (`id`, `username`, `email`, `password`, `first_name`, `last_name`, `phone`, `date_of_birth`, `profile_picture`, `bio`, `current_position`, `experience_level`, `preferred_interview_duration`, `created_at`, `updated_at`) VALUES
(1, 'Chandana', 'chandana@example.com', 'pbkdf2:sha256:600000$xfhyKUIem7Sd1B64$aede939a8bc6179f8a02aa88eb47a1e22cb7ea9180619e68429a25727572f1d7', NULL, NULL, NULL, NULL, NULL, NULL, NULL, 'entry', 5, '2025-08-29 00:15:42', '2025-11-09 22:35:18'),
(2, 'chundu1', 'chandu1@gmail.com', 'pbkdf2:sha256:600000$nT9pfAmFyWZFGJDV$8fb2cdaf768faefb515d8c063f288a6c69b6efacfe8c324dfe091c0ebc908d93', NULL, NULL, NULL, NULL, NULL, NULL, NULL, 'entry', 5, '2025-11-09 22:40:28', '2025-11-09 22:40:28'),
(3, 'Lakshmi', 'lakshmi1272004@gmail.com', 'pbkdf2:sha256:600000$dSAdmFu7jRGMdbk7$ceb347bce8f4eb8b525673d2de5f551c9051001c4f9e4cc71ae1bc9726b07bc9', NULL, NULL, NULL, NULL, NULL, NULL, NULL, 'entry', 5, '2025-11-16 11:25:21', '2025-11-16 11:25:21'),
(4, 'sinchu', 'sinchu@gmail.com', 'pbkdf2:sha256:600000$ZrLYfsrIktNZNRCy$ad082da6a1eacae78610dbc744a7ff15d9ec90157a40e2c8d9286424e4f98bd2', NULL, NULL, NULL, NULL, NULL, NULL, NULL, 'entry', 5, '2025-11-20 20:39:30', '2025-11-20 20:39:30');

-- --------------------------------------------------------

-- Set AUTO_INCREMENT values
ALTER TABLE `roles` AUTO_INCREMENT = 18;
ALTER TABLE `questions` AUTO_INCREMENT = 205;
ALTER TABLE `users` AUTO_INCREMENT = 5;
ALTER TABLE `user_resumes` AUTO_INCREMENT = 4;
ALTER TABLE `interview_sessions` AUTO_INCREMENT = 60;

COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;

-- End of dump
--
-- This dump contains:
-- • 17 job roles (Frontend Developer, Backend Developer, Data Analyst, etc.)
-- • 204 interview questions across all difficulty levels
-- • 4 user accounts with authentication data
-- • Complete database structure compatible with MySQL 5.7+ and Windows
--
-- To import this dump into MySQL:
-- 1. Create a new database: CREATE DATABASE interview_tool;
-- 2. Import this file: mysql -u username -p interview_tool < interview_tool_database_dump_mysql_windows.sql
--
-- For Windows users:
-- 1. Use MySQL Workbench or phpMyAdmin
-- 2. Or use command line: mysql -u root -p < interview_tool_database_dump_mysql_windows.sql
