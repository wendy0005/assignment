import java.util.InputMismatchException;
import java.util.Locale;
import java.util.NoSuchElementException;
import java.util.Scanner;

public class DivisionProgram {
    public static void main(String[] args) {
        try (Scanner input = new Scanner(System.in).useLocale(Locale.ROOT)) {
            int numerator = readInteger(input, "first integer (numerator)");
            int denominator = readInteger(input, "second integer (divisor)");

            if (denominator == 0) {
                System.out.println("Error: Division by zero is not allowed.");
                return;
            }

            double result = (double) numerator / denominator;
            System.out.println("Division result: " + result);
        } catch (InputMismatchException exception) {
            System.out.println("Error: Enter a whole number in the Java int range.");
        } catch (NoSuchElementException exception) {
            System.out.println("Error: Input ended before two integers were entered.");
        }
    }

    private static int readInteger(Scanner input, String label) {
        System.out.print("Enter the " + label + ": ");
        return input.nextInt();
    }
}
