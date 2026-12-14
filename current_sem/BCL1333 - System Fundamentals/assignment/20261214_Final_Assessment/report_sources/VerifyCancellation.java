class VerifyCancellation {
    public static void main(String[] args) throws Exception {
        Thread.currentThread().interrupt();
        Main.main(new String[]{"100000000"});
        if (!Thread.interrupted()) {
            throw new AssertionError("The main thread interrupt flag was not restored");
        }
        for (Thread thread : Thread.getAllStackTraces().keySet()) {
            if (thread instanceof Worker) {
                thread.join(2000);
                if (thread.isAlive()) {
                    throw new AssertionError("Worker did not stop after interruption");
                }
            }
        }
        System.out.println("Verified restored interrupt status and worker termination");
    }
}
