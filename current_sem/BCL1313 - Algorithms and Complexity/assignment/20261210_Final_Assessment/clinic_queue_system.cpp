/*
 * ============================================================================
 * File:        clinic_queue_system.cpp
 * Course:      BCL1313 / BCC1313 - Algorithms and Complexity
 * Assessment:  Final Assessment (40%) - Customer Service Queue Simulation
 * Domain:      Clinic / Hospital Outpatient Waiting List
 * Student:     Chan Jing Yi (SUOL2500321)
 * Date:        10 December 2026
 * Standard:    C++17
 * Compile:     g++ -std=c++17 -Wall -Wextra -pedantic clinic_queue_system.cpp -o clinic_queue_system
 *
 * Description:
 *   Menu-driven console application simulating a clinic outpatient waiting
 *   list using a custom singly linked list Queue Abstract Data Type (ADT).
 *   Implements priority triage through a two-queue architecture:
 *     1. Priority Queue: Senior citizens (age >= 60) and pregnant women.
 *     2. Normal Queue:   All standard patients.
 *   Within each tier, strict First-In, First-Out (FIFO) ordering is enforced
 *   in O(1) time for enqueue, dequeue, and peek operations.
 * ============================================================================
 */

#include <algorithm>
#include <cctype>
#include <iomanip>
#include <iostream>
#include <limits>
#include <sstream>
#include <string>

// ============================================================================
// Data Model: Customer (Clinic Patient Record)
// ============================================================================

/**
 * Represents a single patient waiting in the clinic queue system.
 */
struct Customer {
    std::string ticketId;        // Unique queue ticket (e.g., P001 or N001)
    std::string name;            // Full name of the patient
    int age;                     // Patient age in completed years (0..120)
    std::string gender;          // Gender classification ("Male", "Female", "Other")
    bool isPregnant;             // True if female patient is currently pregnant
    std::string serviceType;     // Requested clinic service category
    bool isPriority;             // True if routed to the priority queue
    std::string priorityReason;  // Explanation of queue tier assignment
};

// ============================================================================
// Custom Queue ADT (Singly Linked List Implementation)
// ============================================================================

/**
 * Implements a FIFO Queue Abstract Data Type using a dynamically allocated
 * singly linked list with front and rear pointers for O(1) enqueue/dequeue.
 */
class CustomerQueue {
private:
    /**
     * Internal linked list node storing one patient record and next link.
     */
    struct Node {
        Customer data;  // Patient payload stored in this node
        Node* next;     // Pointer to the subsequent node (nullptr at rear)

        explicit Node(const Customer& customerData)
            : data(customerData), next(nullptr) {}
    };

    Node* frontNode;  // Pointer to the oldest (next-to-be-served) node
    Node* rearNode;   // Pointer to the most recently enqueued node
    int count;        // Current number of patients stored in the queue

public:
    /**
     * Constructs an empty queue.
     * Input:  None.
     * Output: Queue initialized with null pointers and zero count.
     */
    CustomerQueue() : frontNode(nullptr), rearNode(nullptr), count(0) {}

    // Disable shallow copying to guarantee safe dynamic memory ownership.
    CustomerQueue(const CustomerQueue&) = delete;
    CustomerQueue& operator=(const CustomerQueue&) = delete;

    /**
     * Destroys the queue and releases all dynamically allocated nodes.
     * Input:  None.
     * Output: All heap memory owned by this queue is freed.
     */
    ~CustomerQueue() {
        clear();
    }

    /**
     * Checks whether the queue currently holds no patients.
     * Input:  None.
     * Output: Returns true if count == 0, false otherwise. Time: O(1).
     */
    bool isEmpty() const {
        return frontNode == nullptr;
    }

    /**
     * Returns the number of patients currently waiting in this queue.
     * Input:  None.
     * Output: Non-negative integer count. Time: O(1).
     */
    int getSize() const {
        return count;
    }

    /**
     * Appends a patient record to the rear of the queue.
     * Input:  customer - Validated Customer struct to insert.
     * Output: Queue size increases by 1; new node becomes rearNode. Time: O(1).
     */
    void enqueue(const Customer& customer) {
        Node* newNode = new Node(customer);

        // Control structure: attach to empty queue or link after current rear.
        if (isEmpty()) {
            frontNode = newNode;
            rearNode = newNode;
        } else {
            rearNode->next = newNode;
            rearNode = newNode;
        }
        ++count;
    }

    /**
     * Removes and retrieves the patient at the front of the queue.
     * Input:  servedCustomer - Output reference receiving the removed record.
     * Output: Returns true if a patient was dequeued; false if queue is empty.
     *         Time: O(1).
     */
    bool dequeue(Customer& servedCustomer) {
        // Control structure: guard against underflow on an empty queue.
        if (isEmpty()) {
            return false;
        }

        Node* nodeToRemove = frontNode;
        servedCustomer = nodeToRemove->data;
        frontNode = frontNode->next;

        // Control structure: reset rearNode when the final node is removed.
        if (frontNode == nullptr) {
            rearNode = nullptr;
        }

        delete nodeToRemove;
        --count;
        return true;
    }

    /**
     * Inspects the front patient without removing them from the queue.
     * Input:  nextCustomer - Output reference receiving the front record.
     * Output: Returns true if queue is non-empty; false otherwise. Time: O(1).
     */
    bool peek(Customer& nextCustomer) const {
        if (isEmpty()) {
            return false;
        }
        nextCustomer = frontNode->data;
        return true;
    }

    /**
     * Removes all nodes from the queue and resets pointers to empty state.
     * Input:  None.
     * Output: Empty queue with zero leaked nodes. Time: O(n).
     */
    void clear() {
        Customer discarded;
        // Control structure: iterate until every node is safely deallocated.
        while (dequeue(discarded)) {
            // Node freed inside dequeue().
        }
    }

    /**
     * Prints all patients in this queue in FIFO order as a formatted table.
     * Input:  out        - Target output stream (e.g., std::cout).
     *         queueTitle - Heading label for the displayed queue tier.
     * Output: Formatted table written to out. Time: O(n).
     */
    void display(std::ostream& out, const std::string& queueTitle) const {
        out << "\n  " << queueTitle << " (Waiting: " << count << ")\n";
        out << "  " << std::string(84, '-') << "\n";

        // Control structure: display clear empty-state notice if no patients wait.
        if (isEmpty()) {
            out << "  [ No patients currently waiting in this queue ]\n";
            out << "  " << std::string(84, '-') << "\n";
            return;
        }

        out << "  " << std::left
            << std::setw(5) << "Pos"
            << std::setw(8) << "Ticket"
            << std::setw(20) << "Patient Name"
            << std::setw(5) << "Age"
            << std::setw(9) << "Gender"
            << std::setw(22) << "Service Type"
            << "Priority Status\n";
        out << "  " << std::string(84, '-') << "\n";

        Node* current = frontNode;
        int position = 1;

        // Control structure: traverse from front to rear preserving FIFO order.
        while (current != nullptr) {
            const Customer& c = current->data;
            std::string displayName = c.name.length() > 18
                ? c.name.substr(0, 15) + "..."
                : c.name;

            out << "  " << std::left
                << std::setw(5) << position
                << std::setw(8) << c.ticketId
                << std::setw(20) << displayName
                << std::setw(5) << c.age
                << std::setw(9) << c.gender
                << std::setw(22) << c.serviceType
                << c.priorityReason << "\n";

            current = current->next;
            ++position;
        }
        out << "  " << std::string(84, '-') << "\n";
    }
};

// ============================================================================
// Queue Manager: Two-Queue Priority Triage Engine
// ============================================================================

/**
 * Coordinates the Priority Queue and Normal Queue for the clinic waiting list.
 * Enforces priority rules (senior citizens age >= 60 or pregnant women) while
 * maintaining FIFO fairness within each queue.
 */
class ClinicQueueManager {
private:
    static constexpr int SENIOR_AGE_THRESHOLD = 60;  // Minimum age for senior priority

    CustomerQueue priorityQueue;  // High-priority queue (seniors & pregnant women)
    CustomerQueue normalQueue;    // Standard FIFO queue for regular patients
    int priorityTicketSeq;        // Running ticket counter for priority queue
    int normalTicketSeq;          // Running ticket counter for normal queue
    int totalServedPriority;      // Count of served priority patients
    int totalServedNormal;        // Count of served standard patients

    /**
     * Formats a zero-padded ticket identifier (e.g., P001 or N003).
     * Input:  prefix - Single-character tier indicator ('P' or 'N').
     *         number - Sequential positive integer ticket number.
     * Output: Formatted ticket string.
     */
    static std::string formatTicketId(char prefix, int number) {
        std::ostringstream oss;
        oss << prefix << std::setw(3) << std::setfill('0') << number;
        return oss.str();
    }

public:
    /**
     * Initializes an empty clinic queue manager with zero counters.
     * Input:  None.
     * Output: Ready-to-use manager with empty queues.
     */
    ClinicQueueManager()
        : priorityTicketSeq(0),
          normalTicketSeq(0),
          totalServedPriority(0),
          totalServedNormal(0) {}

    /**
     * Evaluates whether a patient qualifies for priority triage.
     * Input:  age        - Patient age in years.
     *         isPregnant - Pregnancy flag (true only for pregnant female patients).
     * Output: Returns true if age >= 60 or isPregnant is true.
     */
    static bool qualifiesForPriority(int age, bool isPregnant) {
        return (age >= SENIOR_AGE_THRESHOLD) || isPregnant;
    }

    /**
     * Produces a human-readable explanation of a patient's queue tier.
     * Input:  age        - Patient age in years.
     *         isPregnant - Pregnancy flag.
     * Output: Descriptive priority reason string.
     */
    static std::string determinePriorityReason(int age, bool isPregnant) {
        const bool isSenior = (age >= SENIOR_AGE_THRESHOLD);

        // Control structure: distinguish combined, single, and standard cases.
        if (isSenior && isPregnant) {
            return "Senior & Pregnant";
        }
        if (isSenior) {
            return "Senior Citizen (60+)";
        }
        if (isPregnant) {
            return "Pregnant Patient";
        }
        return "Standard";
    }

    /**
     * Registers a new patient, assigns a ticket, and enqueues them in the
     * appropriate queue tier in O(1) time.
     * Input:  name        - Patient full name.
     *         age         - Patient age (0..120).
     *         gender      - Normalized gender string.
     *         isPregnant  - Pregnancy status flag.
     *         serviceType - Selected clinic service category.
     * Output: Returns the populated Customer record that was enqueued.
     */
    Customer addCustomer(const std::string& name,
                         int age,
                         const std::string& gender,
                         bool isPregnant,
                         const std::string& serviceType) {
        // Enforce domain invariant: pregnancy applies only to female patients.
        const bool effectivePregnant = (gender == "Female") && isPregnant;
        const bool priority = qualifiesForPriority(age, effectivePregnant);

        Customer patient;
        patient.name = name;
        patient.age = age;
        patient.gender = gender;
        patient.isPregnant = effectivePregnant;
        patient.serviceType = serviceType;
        patient.isPriority = priority;
        patient.priorityReason = determinePriorityReason(age, effectivePregnant);

        // Control structure: route to priorityQueue or normalQueue in O(1) time.
        if (priority) {
            ++priorityTicketSeq;
            patient.ticketId = formatTicketId('P', priorityTicketSeq);
            priorityQueue.enqueue(patient);
        } else {
            ++normalTicketSeq;
            patient.ticketId = formatTicketId('N', normalTicketSeq);
            normalQueue.enqueue(patient);
        }

        return patient;
    }

    /**
     * Serves the next patient according to priority-first FIFO policy.
     * Input:  servedOut - Output reference receiving the served patient record.
     * Output: Returns true if a patient was served; false if both queues are empty.
     *         Time: O(1).
     */
    bool serveNextCustomer(Customer& servedOut) {
        // Control structure: always check priorityQueue before normalQueue.
        if (!priorityQueue.isEmpty()) {
            priorityQueue.dequeue(servedOut);
            ++totalServedPriority;
            return true;
        }
        if (!normalQueue.isEmpty()) {
            normalQueue.dequeue(servedOut);
            ++totalServedNormal;
            return true;
        }
        return false;
    }

    /**
     * Peeks at the patient who will be served next without modifying queues.
     * Input:  nextOut - Output reference receiving the next patient record.
     * Output: Returns true if any patient is waiting; false otherwise. Time: O(1).
     */
    bool peekNextCustomer(Customer& nextOut) const {
        if (!priorityQueue.isEmpty()) {
            return priorityQueue.peek(nextOut);
        }
        return normalQueue.peek(nextOut);
    }

    /**
     * Renders the complete clinic queue dashboard (priority queue, normal queue,
     * next-to-serve indicator, and live counters).
     * Input:  out - Target output stream.
     * Output: Formatted status report written to out. Time: O(n).
     */
    void displayCurrentQueue(std::ostream& out) const {
        out << "\n========================================================================================\n";
        out << "                         CURRENT CLINIC WAITING LIST STATUS\n";
        out << "========================================================================================\n";

        priorityQueue.display(out, "[PRIORITY QUEUE] Senior Citizens (Age >= 60) & Pregnant Women");
        normalQueue.display(out, "[NORMAL QUEUE]   Standard Patients (FIFO)");

        out << "\n  Summary: Priority Waiting = " << priorityQueue.getSize()
            << " | Normal Waiting = " << normalQueue.getSize()
            << " | Total Waiting = " << getTotalWaitingCount()
            << " | Total Served = " << getTotalServedCount() << "\n";

        Customer nextPatient;
        // Control structure: preview next patient if at least one is waiting.
        if (peekNextCustomer(nextPatient)) {
            out << "  Next to be Served: [" << nextPatient.ticketId << "] "
                << nextPatient.name << " (" << nextPatient.serviceType
                << " - " << nextPatient.priorityReason << ")\n";
        } else {
            out << "  Next to be Served: None (all queues are currently empty)\n";
        }
        out << "========================================================================================\n";
    }

    // Accessors for testing and session reporting.
    int getPriorityWaitingCount() const { return priorityQueue.getSize(); }
    int getNormalWaitingCount() const { return normalQueue.getSize(); }
    int getTotalWaitingCount() const { return priorityQueue.getSize() + normalQueue.getSize(); }
    int getTotalServedPriority() const { return totalServedPriority; }
    int getTotalServedNormal() const { return totalServedNormal; }
    int getTotalServedCount() const { return totalServedPriority + totalServedNormal; }
};

// ============================================================================
// Interactive Console Application Layer
// ============================================================================

/**
 * Provides the menu-driven user interface and validated console input routines
 * for operating ClinicQueueManager.
 */
class ClinicConsoleApp {
private:
    ClinicQueueManager manager;  // Underlying two-queue triage engine
    std::istream& in;            // Input stream reference (default: std::cin)
    std::ostream& out;           // Output stream reference (default: std::cout)

    /**
     * Removes leading and trailing whitespace characters from a string.
     * Input:  raw - Unprocessed input string.
     * Output: Trimmed string.
     */
    static std::string trim(const std::string& raw) {
        const std::size_t first = raw.find_first_not_of(" \t\r\n");
        if (first == std::string::npos) {
            return "";
        }
        const std::size_t last = raw.find_last_not_of(" \t\r\n");
        return raw.substr(first, last - first + 1);
    }

    /**
     * Converts a string to lowercase for case-insensitive input matching.
     * Input:  text - Source string.
     * Output: Lowercase copy of text.
     */
    static std::string toLower(std::string text) {
        std::transform(text.begin(), text.end(), text.begin(),
                       [](unsigned char ch) { return static_cast<char>(std::tolower(ch)); });
        return text;
    }

    /**
     * Reads a validated integer within [minVal, maxVal].
     * Input:  prompt  - Prompt text displayed to the user.
     *         minVal  - Lower inclusive bound.
     *         maxVal  - Upper inclusive bound.
     *         value   - Output reference for the parsed integer.
     * Output: Returns true on valid input; false only if EOF is reached.
     */
    bool readIntInRange(const std::string& prompt, int minVal, int maxVal, int& value) {
        std::string line;
        // Control structure: repeat until a strictly valid integer in range is entered.
        while (true) {
            out << prompt;
            if (!std::getline(in, line)) {
                return false;
            }
            line = trim(line);

            std::istringstream iss(line);
            int parsed = 0;
            char extra = '\0';

            // Reject empty lines, non-numeric text, trailing characters, or out-of-range values.
            if (iss >> parsed && !(iss >> extra) && parsed >= minVal && parsed <= maxVal) {
                value = parsed;
                return true;
            }
            out << "  [Error] Invalid input. Please enter a whole number between "
                << minVal << " and " << maxVal << ".\n";
        }
    }

    /**
     * Reads a non-empty text field (such as a patient's name).
     * Input:  prompt - Prompt text displayed to the user.
     *         result - Output reference for the trimmed non-empty string.
     * Output: Returns true on valid input; false if EOF is reached.
     */
    bool readNonEmptyText(const std::string& prompt, std::string& result) {
        std::string line;
        // Control structure: re-prompt whenever the user enters blank text.
        while (true) {
            out << prompt;
            if (!std::getline(in, line)) {
                return false;
            }
            line = trim(line);
            if (!line.empty()) {
                result = line;
                return true;
            }
            out << "  [Error] This field cannot be empty. Please try again.\n";
        }
    }

    /**
     * Prompts the user to enter a valid gender classification.
     * Input:  genderOut - Output reference receiving "Male", "Female", or "Other".
     * Output: Returns true on valid input; false if EOF is reached.
     */
    bool readGender(std::string& genderOut) {
        std::string line;
        // Control structure: validate against accepted gender codes.
        while (true) {
            out << "  Enter Gender (M = Male, F = Female, O = Other): ";
            if (!std::getline(in, line)) {
                return false;
            }
            const std::string lower = toLower(trim(line));
            if (lower == "m" || lower == "male") {
                genderOut = "Male";
                return true;
            }
            if (lower == "f" || lower == "female") {
                genderOut = "Female";
                return true;
            }
            if (lower == "o" || lower == "other") {
                genderOut = "Other";
                return true;
            }
            out << "  [Error] Please enter M (Male), F (Female), or O (Other).\n";
        }
    }

    /**
     * Prompts for pregnancy status when the patient's gender is Female.
     * Input:  gender      - Previously validated gender string.
     *         pregnantOut - Output reference receiving true or false.
     * Output: Returns true on valid input; false if EOF is reached.
     */
    bool readPregnancyStatus(const std::string& gender, bool& pregnantOut) {
        // Control structure: skip prompt for non-female patients.
        if (gender != "Female") {
            pregnantOut = false;
            return true;
        }

        std::string line;
        while (true) {
            out << "  Is the patient pregnant? (Y/N): ";
            if (!std::getline(in, line)) {
                return false;
            }
            const std::string lower = toLower(trim(line));
            if (lower == "y" || lower == "yes") {
                pregnantOut = true;
                return true;
            }
            if (lower == "n" || lower == "no") {
                pregnantOut = false;
                return true;
            }
            out << "  [Error] Please enter Y (Yes) or N (No).\n";
        }
    }

    /**
     * Displays service categories and captures a valid service selection.
     * Input:  serviceOut - Output reference receiving the chosen service label.
     * Output: Returns true on valid input; false if EOF is reached.
     */
    bool readServiceType(std::string& serviceOut) {
        out << "  Select Service Type:\n"
            << "    1. General Consultation\n"
            << "    2. Specialist Referral\n"
            << "    3. Pharmacy & Lab\n"
            << "    4. Vaccination & Checkup\n";

        int option = 0;
        if (!readIntInRange("  Enter service option (1-4): ", 1, 4, option)) {
            return false;
        }

        // Control structure: map numeric selection to canonical service label.
        switch (option) {
            case 1:  serviceOut = "General Consultation"; break;
            case 2:  serviceOut = "Specialist Referral"; break;
            case 3:  serviceOut = "Pharmacy & Lab"; break;
            default: serviceOut = "Vaccination & Checkup"; break;
        }
        return true;
    }

    /**
     * Displays the main menu banner and options.
     * Input:  None.
     * Output: Menu printed to out.
     */
    void printMainMenu() const {
        out << "\n============================================================\n";
        out << "        CLINIC WAITING LIST - CUSTOMER QUEUE SYSTEM\n";
        out << "============================================================\n";
        out << "  1. Add New Customer (Register Patient)\n";
        out << "  2. Serve Next Customer\n";
        out << "  3. Display Current Queue\n";
        out << "  4. Exit\n";
        out << "------------------------------------------------------------\n";
        out << "  Waiting Now -> Priority: " << manager.getPriorityWaitingCount()
            << " | Normal: " << manager.getNormalWaitingCount()
            << " | Served: " << manager.getTotalServedCount() << "\n";
        out << "------------------------------------------------------------\n";
    }

    /**
     * Handles Option 1: collects patient details and adds them to the queue.
     * Input:  Interactive user fields from in.
     * Output: Prints registration confirmation with assigned ticket and tier.
     */
    bool handleAddCustomer() {
        out << "\n--- Register New Patient ---\n";

        std::string name;
        int age = 0;
        std::string gender;
        bool isPregnant = false;
        std::string serviceType;

        if (!readNonEmptyText("  Enter Patient Name: ", name)) return false;
        if (!readIntInRange("  Enter Patient Age (0-120): ", 0, 120, age)) return false;
        if (!readGender(gender)) return false;
        if (!readPregnancyStatus(gender, isPregnant)) return false;
        if (!readServiceType(serviceType)) return false;

        const Customer added = manager.addCustomer(name, age, gender, isPregnant, serviceType);

        out << "\n  [Success] Patient added to the "
            << (added.isPriority ? "PRIORITY" : "NORMAL") << " queue.\n"
            << "            Ticket ID : " << added.ticketId << "\n"
            << "            Name      : " << added.name << "\n"
            << "            Age/Gender: " << added.age << " / " << added.gender << "\n"
            << "            Service   : " << added.serviceType << "\n"
            << "            Status    : " << added.priorityReason << "\n";
        return true;
    }

    /**
     * Handles Option 2: dequeues and displays the next patient to be served.
     * Input:  None.
     * Output: Prints served patient details or an empty-queue notice.
     */
    void handleServeCustomer() {
        out << "\n--- Serve Next Patient ---\n";
        Customer served;

        // Control structure: distinguish successful service from empty queues.
        if (manager.serveNextCustomer(served)) {
            out << "  [Now Serving] Ticket " << served.ticketId << " - " << served.name << "\n"
                << "                Queue Tier : "
                << (served.isPriority ? "PRIORITY QUEUE" : "NORMAL QUEUE") << "\n"
                << "                Age/Gender : " << served.age << " / " << served.gender << "\n"
                << "                Service    : " << served.serviceType << "\n"
                << "                Category   : " << served.priorityReason << "\n";
        } else {
            out << "  [Notice] Both Priority and Normal queues are empty. "
                << "No patients waiting to be served.\n";
        }
    }

    /**
     * Handles Option 4: displays a concise session summary before exiting.
     * Input:  None.
     * Output: Prints total served and remaining patient counts.
     */
    void handleExit() const {
        out << "\n============================================================\n";
        out << "                     SESSION SUMMARY\n";
        out << "============================================================\n";
        out << "  Priority Patients Served : " << manager.getTotalServedPriority() << "\n";
        out << "  Normal Patients Served   : " << manager.getTotalServedNormal() << "\n";
        out << "  Total Patients Served    : " << manager.getTotalServedCount() << "\n";
        out << "  Patients Still Waiting   : " << manager.getTotalWaitingCount() << "\n";
        out << "------------------------------------------------------------\n";
        out << "  Thank you for using the Clinic Waiting List Queue System.\n";
        out << "============================================================\n";
    }

public:
    /**
     * Constructs the console application bound to the supplied I/O streams.
     * Input:  inputStream  - Input stream for user commands.
     *         outputStream - Output stream for prompts and tables.
     * Output: Ready console application instance.
     */
    ClinicConsoleApp(std::istream& inputStream, std::ostream& outputStream)
        : in(inputStream), out(outputStream) {}

    /**
     * Executes the main menu event loop until Option 4 (Exit) or EOF.
     * Input:  Menu selections from in.
     * Output: Interactive console session printed to out.
     */
    void run() {
        bool running = true;
        // Control structure: main menu loop driven by validated user choice.
        while (running) {
            printMainMenu();
            int choice = 0;
            if (!readIntInRange("  Select an option (1-4): ", 1, 4, choice)) {
                out << "\n  [Notice] Input stream closed. Exiting system.\n";
                handleExit();
                break;
            }

            // Control structure: dispatch selected menu operation.
            switch (choice) {
                case 1:
                    if (!handleAddCustomer()) {
                        out << "\n  [Notice] Input stream closed during registration. Exiting.\n";
                        handleExit();
                        running = false;
                    }
                    break;
                case 2:
                    handleServeCustomer();
                    break;
                case 3:
                    manager.displayCurrentQueue(out);
                    break;
                case 4:
                    handleExit();
                    running = false;
                    break;
                default:
                    break;
            }
        }
    }
};

// ============================================================================
// Program Entry Point
// ============================================================================

#ifndef CLINIC_QUEUE_NO_MAIN
/**
 * Application entry point.
 * Input:  None (reads interactively from standard input).
 * Output: Returns 0 on normal termination.
 */
int main() {
    ClinicConsoleApp app(std::cin, std::cout);
    app.run();
    return 0;
}
#endif
