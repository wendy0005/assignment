  public class Main {
     public static void main(String[] args) {
         int repetitions = 200000;
         // Check input
         try {
             if (args.length > 0) {
                 repetitions = Integer.parseInt(args[0]);
             }
             if (repetitions <= 0) {
                 System.out.println("Number of operations must be positive.");
                 return;
             }
         } catch (NumberFormatException e) {
             System.out.println("Invalid input. Please enter a number.");
             return;
         }
         System.out.println("MULTITHREADED TASK PROCESSING SYSTEM");
         System.out.println("------------------------------------");
         // Version A: Without synchronization
         runTest("Without Synchronization", false, repetitions);
         // Version B: With synchronization
         runTest("With Synchronization", true, repetitions);
     }
public static void runTest(String title,
                  boolean useSynchronization,
                  int repetitions) {
    Counter counter = new Counter();
    Worker worker1 = new Worker(counter, repetitions, useSynchronization);
    Worker worker2 = new Worker(counter, repetitions, useSynchronization);
    long startTime = System.nanoTime();
    worker1.start();
    worker2.start();
    try {
        worker1.join();
        worker2.join();
    } catch (InterruptedException e) {
        System.out.println("Thread interrupted.");
        Thread.currentThread().interrupt();
        return;
    }
    long endTime = System.nanoTime();
    long executionTime = endTime - startTime;
        System.out.println("\n" + title);
        System.out.println("Expected result: " + (2L * repetitions));
        System.out.println("Actual result: " + counter.getValue());
        System.out.println("Execution time: " +
              (executionTime / 1_000_000.0) + " ms");
      }
  }
  // Shared counter
  class Counter {
      private int value = 0;
      public void incrementNaive() {
          value++;
      }
      // TODO 1: Add synchronization to this method
      public void incrementSynchronized() {
          value++;
      }
      public int getValue() {
          return value;
      }
  }
  // Worker thread
  class Worker extends Thread {
      private Counter counter;
      private int repetitions;
      private boolean useSynchronization;
      public Worker(Counter counter, int repetitions,
                   boolean useSynchronization) {
          this.counter = counter;
          this.repetitions = repetitions;
          this.useSynchronization = useSynchronization;
      }
      @Override
      public void run() {
          // DELIBERATE BUG: The loop condition is incorrect.
          // Students must identify and correct it.
          for (int i = 1; i < repetitions; i++) {
              if (useSynchronization) {
                  counter.incrementSynchronized();
              } else {
                  counter.incrementNaive();
              }
          }
      }
  }
