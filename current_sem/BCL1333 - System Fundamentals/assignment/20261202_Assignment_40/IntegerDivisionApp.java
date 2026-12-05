import java.util.InputMismatchException;
import java.util.Scanner;

/**
 * IntegerDivisionApp accepts two integers from standard input,
 * performs integer division safely, and handles common input and
 * arithmetic errors with clear diagnostic messages.
 */
public class IntegerDivisionApp {

    public static void main(String[] args) {
        Scanner scanner = new Scanner(System.in);
        boolean continueRunning = true;

        System.out.println("=== College Integer Division Utility ===");

        while (continueRunning) {
            try {
                System.out.print("Enter the dividend (integer): ");
                int dividend = scanner.nextInt();

                System.out.print("Enter the divisor (integer): ");
                int divisor = scanner.nextInt();

                if (divisor == 0) {
                    System.out.println("Error: Division by zero is undefined. Please enter a non-zero divisor.");
                } else {
                    int quotient = dividend / divisor;
                    int remainder = dividend % divisor;
                    double exactResult = (double) dividend / divisor;

                    System.out.printf("Result: %d / %d = %d (remainder %d), exact value = %.4f%n",
                            dividend, divisor, quotient, remainder, exactResult);
                }
            } catch (InputMismatchException ex) {
                System.out.println("Error: Invalid input detected. Please enter valid whole integers only.");
                scanner.nextLine(); // Clear invalid token from the input buffer
            } catch (ArithmeticException ex) {
                System.out.println("Error: Arithmetic failure occurred (" + ex.getMessage() + ").");
            }

            System.out.print("Do you want to perform another division? (y/n): ");
            String choice = scanner.next().trim().toLowerCase();
            if (!choice.equals("y") && !choice.equals("yes")) {
                continueRunning = false;
            }
        }

        System.out.println("Program terminated cleanly. Goodbye.");
        scanner.close();
    }
}
