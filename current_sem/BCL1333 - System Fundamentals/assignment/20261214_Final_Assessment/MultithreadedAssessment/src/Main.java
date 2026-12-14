import java.util.Locale;

public class Main {
    private static final int DEFAULT_REPETITIONS = 200_000;

    public static void main(String[] args) {
        int repetitions = DEFAULT_REPETITIONS;
        if (args.length > 1) {
            System.err.println("Usage: java Main [operations per worker]");
            return;
        }
        try {
            if (args.length == 1) {
                repetitions = Integer.parseInt(args[0]);
            }
        } catch (NumberFormatException e) {
            System.err.println("Invalid input. Enter a positive whole number within the int range.");
            return;
        }
        if (repetitions <= 0) {
            System.err.println("Number of operations must be positive.");
            return;
        }

        System.out.println("MULTITHREADED TASK PROCESSING SYSTEM");
        System.out.println("------------------------------------");
        System.out.println("Operations per worker: " + repetitions);
        if (runTest("Without Synchronization", false, repetitions)) {
            runTest("With Synchronization", true, repetitions);
        }
    }

    private static boolean runTest(String title, boolean useSynchronization, int repetitions) {
        Counter counter = new Counter();
        Worker worker1 = new Worker("Worker 1", counter, repetitions, useSynchronization);
        Worker worker2 = new Worker("Worker 2", counter, repetitions, useSynchronization);

        long startTime = System.nanoTime();
        worker1.start();
        worker2.start();
        try {
            worker1.join();
            worker2.join();
        } catch (InterruptedException e) {
            worker1.interrupt();
            worker2.interrupt();
            Thread.currentThread().interrupt();
            System.err.println("Main thread interrupted. Trial cancelled.");
            return false;
        }
        long elapsedNanos = System.nanoTime() - startTime;

        System.out.println("\n" + title);
        System.out.println("Expected result: " + (2L * repetitions));
        System.out.println("Actual result: " + counter.getValue());
        System.out.printf(Locale.ROOT, "Execution time: %.6f ms%n", elapsedNanos / 1_000_000.0);
        return true;
    }
}

class Counter {
    private long value;

    public void incrementNaive() {
        value++;
    }

    public synchronized void incrementSynchronized() {
        value++;
    }

    public long getValue() {
        return value;
    }
}

class Worker extends Thread {
    private final Counter counter;
    private final int repetitions;
    private final boolean useSynchronization;

    Worker(String name, Counter counter, int repetitions, boolean useSynchronization) {
        super(name);
        this.counter = counter;
        this.repetitions = repetitions;
        this.useSynchronization = useSynchronization;
    }

    @Override
    public void run() {
        for (int i = 0; i < repetitions && !isInterrupted(); i++) {
            if (useSynchronization) {
                counter.incrementSynchronized();
            } else {
                counter.incrementNaive();
            }
        }
    }
}
