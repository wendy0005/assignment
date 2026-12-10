/*
 * Automated unit and integration tests for clinic_queue_system.cpp
 */

#define CLINIC_QUEUE_NO_MAIN
#include "clinic_queue_system.cpp"

#include <cassert>
#include <iostream>
#include <sstream>
#include <string>

static void testEmptyQueueBehavior() {
    ClinicQueueManager mgr;
    assert(mgr.getPriorityWaitingCount() == 0);
    assert(mgr.getNormalWaitingCount() == 0);
    assert(mgr.getTotalWaitingCount() == 0);
    assert(mgr.getTotalServedCount() == 0);

    Customer out;
    assert(!mgr.peekNextCustomer(out));
    assert(!mgr.serveNextCustomer(out));
    std::cout << "[PASS] TC01: Empty queue peek and dequeue underflow protection\n";
}

static void testNormalFifoOrder() {
    ClinicQueueManager mgr;
    Customer c1 = mgr.addCustomer("Daniel Tan", 29, "Male", false, "General Consultation");
    Customer c2 = mgr.addCustomer("Nurul Aina", 34, "Female", false, "Pharmacy & Lab");
    Customer c3 = mgr.addCustomer("Kavitha Nair", 59, "Female", false, "Vaccination & Checkup");

    assert(c1.ticketId == "N001" && !c1.isPriority);
    assert(c2.ticketId == "N002" && !c2.isPriority);
    assert(c3.ticketId == "N003" && !c3.isPriority);
    assert(mgr.getNormalWaitingCount() == 3);
    assert(mgr.getPriorityWaitingCount() == 0);

    Customer served;
    assert(mgr.serveNextCustomer(served) && served.ticketId == "N001" && served.name == "Daniel Tan");
    assert(mgr.serveNextCustomer(served) && served.ticketId == "N002" && served.name == "Nurul Aina");
    assert(mgr.serveNextCustomer(served) && served.ticketId == "N003" && served.name == "Kavitha Nair");
    assert(!mgr.serveNextCustomer(served));
    assert(mgr.getTotalServedNormal() == 3);
    std::cout << "[PASS] TC02: Normal queue strict FIFO ordering & age=59 boundary\n";
}

static void testPriorityTriageAndBoundaries() {
    ClinicQueueManager mgr;

    // Add normal patient first
    Customer n1 = mgr.addCustomer("Lim Wei Jie", 25, "Male", false, "General Consultation");
    // Add senior boundary age = 60
    Customer p1 = mgr.addCustomer("Ahmad Salleh", 60, "Male", false, "Specialist Referral");
    // Add pregnant female patient
    Customer p2 = mgr.addCustomer("Siti Farah", 28, "Female", true, "General Consultation");
    // Add non-female with pregnant flag=true (domain invariant must ignore pregnancy)
    Customer n2 = mgr.addCustomer("Rajesh Kumar", 35, "Male", true, "Pharmacy & Lab");
    // Add senior citizen aged 74
    Customer p3 = mgr.addCustomer("Mdm. Chong Mei", 74, "Female", false, "Pharmacy & Lab");

    assert(!n1.isPriority && n1.ticketId == "N001");
    assert(p1.isPriority && p1.ticketId == "P001" && p1.priorityReason == "Senior Citizen (60+)");
    assert(p2.isPriority && p2.ticketId == "P002" && p2.priorityReason == "Pregnant Patient");
    assert(!n2.isPriority && !n2.isPregnant && n2.ticketId == "N002");
    assert(p3.isPriority && p3.ticketId == "P003");

    assert(mgr.getPriorityWaitingCount() == 3);
    assert(mgr.getNormalWaitingCount() == 2);

    // Priority patients served first in FIFO order: P001 -> P002 -> P003
    Customer s;
    assert(mgr.serveNextCustomer(s) && s.ticketId == "P001");
    assert(mgr.serveNextCustomer(s) && s.ticketId == "P002");
    assert(mgr.serveNextCustomer(s) && s.ticketId == "P003");
    // Then normal patients in FIFO order: N001 -> N002
    assert(mgr.serveNextCustomer(s) && s.ticketId == "N001");
    assert(mgr.serveNextCustomer(s) && s.ticketId == "N002");
    assert(mgr.getTotalServedPriority() == 3);
    assert(mgr.getTotalServedNormal() == 2);
    assert(mgr.getTotalServedCount() == 5);
    std::cout << "[PASS] TC03: Priority triage (age >= 60, pregnant female, FIFO within tier)\n";
}

static void testDynamicPreemption() {
    ClinicQueueManager mgr;
    mgr.addCustomer("Normal One", 30, "Male", false, "General Consultation");
    mgr.addCustomer("Normal Two", 31, "Female", false, "General Consultation");

    Customer s;
    assert(mgr.serveNextCustomer(s) && s.ticketId == "N001");

    // New pregnant patient arrives while Normal Two is still waiting
    mgr.addCustomer("Urgent Mom", 27, "Female", true, "Specialist Referral");
    assert(mgr.serveNextCustomer(s) && s.ticketId == "P001" && s.name == "Urgent Mom");
    assert(mgr.serveNextCustomer(s) && s.ticketId == "N002" && s.name == "Normal Two");
    std::cout << "[PASS] TC04: Dynamic priority arrival preempts remaining normal queue\n";
}

static void testInteractiveInputValidation() {
    std::istringstream fakeInput(
        "9\n"          // invalid menu option
        "abc\n"        // non-numeric menu option
        "2\n"          // serve from empty queue
        "1\n"          // add customer
        "   \n"        // empty name rejected
        "Aisha Rahman\n"
        "-5\n"         // negative age rejected
        "150\n"        // out-of-range age rejected
        "29\n"         // valid age
        "X\n"          // invalid gender rejected
        "F\n"          // Female
        "maybe\n"      // invalid pregnancy answer rejected
        "Y\n"          // Pregnant = Yes
        "5\n"          // invalid service option rejected
        "1\n"          // General Consultation
        "3\n"          // display current queue
        "2\n"          // serve Aisha
        "4\n"          // exit
    );
    std::ostringstream fakeOutput;
    ClinicConsoleApp app(fakeInput, fakeOutput);
    app.run();

    const std::string log = fakeOutput.str();
    assert(log.find("[Error] Invalid input.") != std::string::npos);
    assert(log.find("[Error] This field cannot be empty.") != std::string::npos);
    assert(log.find("[Error] Please enter M (Male), F (Female), or O (Other).") != std::string::npos);
    assert(log.find("[Error] Please enter Y (Yes) or N (No).") != std::string::npos);
    assert(log.find("[Notice] Both Priority and Normal queues are empty.") != std::string::npos);
    assert(log.find("Ticket ID : P001") != std::string::npos);
    assert(log.find("[Now Serving] Ticket P001 - Aisha Rahman") != std::string::npos);
    assert(log.find("Total Patients Served    : 1") != std::string::npos);
    std::cout << "[PASS] TC05: Interactive console input validation and session lifecycle\n";
}

static void testHighVolumeStress() {
    ClinicQueueManager mgr;
    const int total = 5000;
    for (int i = 0; i < total; ++i) {
        bool makeSenior = (i % 5 == 0);
        mgr.addCustomer("Patient_" + std::to_string(i), makeSenior ? 65 : 30,
                        "Male", false, "General Consultation");
    }
    assert(mgr.getPriorityWaitingCount() == 1000);
    assert(mgr.getNormalWaitingCount() == 4000);

    Customer s;
    for (int i = 0; i < 1000; ++i) {
        assert(mgr.serveNextCustomer(s) && s.isPriority);
    }
    for (int i = 0; i < 4000; ++i) {
        assert(mgr.serveNextCustomer(s) && !s.isPriority);
    }
    assert(!mgr.serveNextCustomer(s));
    assert(mgr.getTotalServedCount() == total);
    std::cout << "[PASS] TC06: High-volume stress test (5,000 enqueues & 5,000 dequeues)\n";
}

int main() {
    testEmptyQueueBehavior();
    testNormalFifoOrder();
    testPriorityTriageAndBoundaries();
    testDynamicPreemption();
    testInteractiveInputValidation();
    testHighVolumeStress();
    std::cout << "\nALL 6 TEST SUITES PASSED SUCCESSFULLY.\n";
    return 0;
}
