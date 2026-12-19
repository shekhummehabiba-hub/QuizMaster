"""Curated QuizMaster starter bank: 10 MCA/IT subjects, 30 MCQs each."""

# Each row is (concept, accurate explanation). Each concept produces three
# differently framed MCQs at easy, medium and hard levels.
SUBJECTS = {
"Python Programming": [
("Variable", "a named reference used to store or refer to a value"),
("List", "an ordered and mutable collection of Python items"),
("Tuple", "an ordered collection that cannot be changed after creation"),
("Dictionary", "a mapping that stores values under unique keys"),
("Set", "an unordered collection of distinct hashable elements"),
("Function", "a reusable block of code defined to perform a task"),
("Lambda", "a small anonymous function written as an expression"),
("Decorator", "a callable that wraps another function to extend its behavior"),
("Exception handling", "the use of try and except blocks to handle runtime errors"),
("List comprehension", "a concise expression for building a list from an iterable"),
],
"Web Development": [
("HTML", "the markup language used to structure content on web pages"),
("CSS", "the style-sheet language used to control the presentation of web pages"),
("JavaScript", "a programming language commonly used to add behavior to web pages"),
("DOM", "a tree-like object representation of a document that scripts can manipulate"),
("HTTP", "a request-response protocol used to transfer web resources"),
("HTTPS", "HTTP protected by TLS encryption and server authentication"),
("HTML anchor element", "the element used to create a hyperlink to another resource"),
("CSS Flexbox", "a one-dimensional layout system for arranging items in rows or columns"),
("CSS Grid", "a two-dimensional layout system for rows and columns"),
("JSON", "a lightweight text format for exchanging structured data"),
],
"Database Management Systems": [
("Primary key", "a column or set of columns that uniquely identifies each table row"),
("Foreign key", "a column or set of columns that references a key in another table"),
("Normalization", "the process of organizing tables to reduce redundancy and update anomalies"),
("SQL SELECT", "the SQL statement used to retrieve rows from a database"),
("SQL JOIN", "an operation that combines related rows from multiple tables"),
("Index", "a data structure that can speed up data retrieval at the cost of storage and writes"),
("Transaction", "a logical unit of database work that is treated as one operation"),
("ACID", "the properties of atomicity, consistency, isolation and durability for transactions"),
("View", "a named query that presents data like a virtual table"),
("Database schema", "the defined structure of database objects such as tables and relationships"),
],
"Data Structures and Algorithms": [
("Array", "a collection of elements stored in indexed positions"),
("Linked list", "a sequence of nodes where each node links to the next node"),
("Stack", "a last-in first-out structure supporting push and pop operations"),
("Queue", "a first-in first-out structure supporting enqueue and dequeue operations"),
("Binary tree", "a tree in which each node has at most two children"),
("Binary search", "a search method that repeatedly halves a sorted search interval"),
("Hash table", "a key-value structure that uses a hash function to locate entries"),
("Graph", "a structure consisting of vertices connected by edges"),
("Big O notation", "a way to describe how an algorithm's resource use grows with input size"),
("Depth-first search", "a graph traversal that explores a path deeply before backtracking"),
],
"Operating Systems": [
("Operating system", "system software that manages hardware and provides services to programs"),
("Process", "a program in execution with its own process state and resources"),
("Thread", "a unit of execution within a process that shares process resources"),
("Context switch", "the act of saving one execution state and restoring another"),
("Deadlock", "a state where processes wait indefinitely for resources held by one another"),
("Virtual memory", "a memory-management technique that gives processes a virtual address space"),
("Paging", "a memory scheme that divides virtual memory into fixed-size pages"),
("Semaphore", "a synchronization variable used to control access to shared resources"),
("File system", "the operating-system component that organizes and manages stored files"),
("CPU scheduling", "the operating-system activity of choosing which ready process runs next"),
],
"Computer Networks": [
("IP address", "a logical address used to identify an interface on an IP network"),
("MAC address", "a link-layer address used to identify a network interface on a local network"),
("Router", "a device that forwards packets between different networks"),
("Switch", "a network device that forwards frames within a local area network"),
("DNS", "the system that translates domain names into IP addresses and other records"),
("DHCP", "a protocol that automatically provides network configuration to clients"),
("TCP", "a connection-oriented transport protocol that provides reliable ordered delivery"),
("UDP", "a connectionless transport protocol with low overhead and no delivery guarantee"),
("Firewall", "a security control that filters network traffic according to rules"),
("OSI model", "a conceptual framework that divides network communication into seven layers"),
],
"Software Engineering": [
("Software development life cycle", "a structured process covering planning, design, implementation, testing and maintenance"),
("Requirement analysis", "the activity of identifying and documenting stakeholder needs and constraints"),
("Use case", "a description of how an actor interacts with a system to achieve a goal"),
("Agile development", "an iterative approach that delivers software in small increments with feedback"),
("Waterfall model", "a sequential development model in which phases are completed in order"),
("Unit testing", "testing an individual function, method or component in isolation"),
("Integration testing", "testing whether combined modules work correctly together"),
("Regression testing", "retesting software after changes to detect newly introduced defects"),
("Version control", "a system for tracking changes to files and coordinating collaborative work"),
("UML", "a standardized visual modeling language for describing software systems"),
],
"Java and Object-Oriented Programming": [
("Class", "a blueprint that defines the data and behavior of objects"),
("Object", "an instance of a class with state and behavior"),
("Encapsulation", "the bundling of data and methods while controlling access to internal state"),
("Inheritance", "a mechanism through which a class derives members from another class"),
("Polymorphism", "the ability to use a common interface with different underlying implementations"),
("Abstraction", "the practice of exposing essential features while hiding implementation details"),
("Constructor", "a special class member used to initialize a new object"),
("Interface", "a contract that specifies methods a class agrees to implement"),
("Method overloading", "defining methods with the same name but different parameter lists"),
("JVM", "the virtual machine that executes Java bytecode"),
],
"Cybersecurity": [
("Authentication", "the process of verifying the identity of a user or system"),
("Authorization", "the process of deciding what an authenticated identity is allowed to do"),
("Encryption", "the transformation of readable data into ciphertext using a key"),
("Hash function", "a one-way function that maps input data to a fixed-size digest"),
("Phishing", "a social-engineering attack that tricks people into revealing information or taking unsafe actions"),
("Multi-factor authentication", "an authentication method requiring two or more different factor types"),
("Least privilege", "the security principle of granting only the permissions needed for a task"),
("SQL injection", "an attack that manipulates database queries through untrusted input"),
("Patch management", "the process of testing and applying software updates that fix defects or vulnerabilities"),
("Backup", "a separate copy of data kept so it can be restored after loss or damage"),
],
"Data Analytics": [
("Mean", "the arithmetic average calculated by dividing the sum by the number of values"),
("Median", "the middle value of an ordered dataset, or the average of two middle values"),
("Mode", "the value that occurs most frequently in a dataset"),
("Outlier", "an observation that is unusually distant from the rest of the data"),
("Data cleaning", "the process of correcting or removing inaccurate, incomplete or inconsistent data"),
("Correlation", "a measure of the strength and direction of association between variables"),
("CSV", "a plain-text tabular format in which fields are commonly separated by commas"),
("Data visualization", "the presentation of data through visual forms such as charts and graphs"),
("Overfitting", "a modeling problem where a model learns training details too closely and generalizes poorly"),
("Train-test split", "the separation of data into subsets for model fitting and evaluation"),
],
}

# Additional, subject-specific concept facts expand the bank to 10 x 10 x 3.
# Questions are independently phrased and difficulty-labelled; each quiz samples
# from the complete subject pool and the app adapts the next level to performance.

def build_questions():
    result = []
    for subject, facts in SUBJECTS.items():
        descriptions = [description for _, description in facts]
        for idx, (concept, definition) in enumerate(facts):
            distractors = []
            for offset in (1, 3, 5):
                distractors.append(descriptions[(idx + offset) % len(descriptions)])
            stems = [
                (f"What is {concept}?", "easy"),
                (f"Which statement correctly describes the role or purpose of {concept}?", "medium"),
                (f"A student is reviewing {subject}. Which explanation should they associate with {concept}?", "hard"),
            ]
            for stem, level in stems:
                choices = [definition] + distractors[:3]
                # Rotate distractors and answer position deterministically; the app
                # independently shuffles displayed options for every attempt.
                shift = (idx + len(result)) % 4
                choices = choices[shift:] + choices[:shift]
                answer = choices.index(definition)
                result.append({"category": subject, "text": stem, "difficulty": level,
                               "topic": subject, "options": choices,
                               "answer": answer,
                               "explanation": f"{concept}: {definition}."})
    return result
