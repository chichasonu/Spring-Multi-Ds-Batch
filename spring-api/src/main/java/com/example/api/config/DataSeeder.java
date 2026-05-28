package com.example.api.config;

import com.example.api.model.Transaction;
import com.example.api.model.Transaction.TransactionType;
import com.example.api.repository.TransactionRepository;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import java.math.BigDecimal;
import java.time.LocalDate;

@Configuration
public class DataSeeder {

    @Bean
    CommandLineRunner seedTransactions(TransactionRepository repo) {
        return args -> {
            if (repo.count() > 0) return;

            Object[][] data = {
                {TransactionType.CREDIT, "5000.00", "Salary deposit", "Salary", "Acme Corp", "2025-05-01"},
                {TransactionType.DEBIT, "1200.00", "Rent payment", "Housing", "Landlord LLC", "2025-05-01"},
                {TransactionType.DEBIT, "85.50", "Grocery shopping", "Groceries", "Whole Foods", "2025-05-03"},
                {TransactionType.DEBIT, "45.00", "Electric bill", "Utilities", "City Power", "2025-05-05"},
                {TransactionType.CREDIT, "250.00", "Freelance payment", "Income", "Client XYZ", "2025-05-07"},
                {TransactionType.DEBIT, "120.00", "Internet service", "Utilities", "Comcast", "2025-05-08"},
                {TransactionType.DEBIT, "65.30", "Gas station", "Transportation", "Shell", "2025-05-10"},
                {TransactionType.DEBIT, "32.99", "Streaming subscription", "Entertainment", "Netflix", "2025-05-10"},
                {TransactionType.CREDIT, "150.00", "Refund from store", "Refund", "Amazon", "2025-05-12"},
                {TransactionType.DEBIT, "200.00", "Car insurance", "Insurance", "Geico", "2025-05-15"},
                {TransactionType.DEBIT, "95.00", "Dinner out", "Dining", "Italian Bistro", "2025-05-15"},
                {TransactionType.CREDIT, "5000.00", "Salary deposit", "Salary", "Acme Corp", "2025-05-16"},
                {TransactionType.DEBIT, "500.00", "Flight tickets", "Travel", "United Airlines", "2025-05-18"},
                {TransactionType.DEBIT, "75.00", "Pharmacy", "Healthcare", "CVS", "2025-05-20"},
                {TransactionType.DEBIT, "110.00", "Grocery shopping", "Groceries", "Trader Joe's", "2025-05-22"},
                {TransactionType.CREDIT, "300.00", "Bonus payout", "Income", "Acme Corp", "2025-05-25"},
                {TransactionType.DEBIT, "49.99", "Gym membership", "Fitness", "Planet Fitness", "2025-05-25"},
                {TransactionType.DEBIT, "28.50", "Coffee shop", "Dining", "Starbucks", "2025-05-27"},
                {TransactionType.CREDIT, "5000.00", "Salary deposit", "Salary", "Acme Corp", "2025-04-01"},
                {TransactionType.DEBIT, "1200.00", "Rent payment", "Housing", "Landlord LLC", "2025-04-01"},
                {TransactionType.DEBIT, "92.00", "Grocery shopping", "Groceries", "Whole Foods", "2025-04-05"},
                {TransactionType.DEBIT, "43.00", "Electric bill", "Utilities", "City Power", "2025-04-07"},
                {TransactionType.CREDIT, "400.00", "Side project income", "Income", "Freelance", "2025-04-10"},
                {TransactionType.DEBIT, "350.00", "New shoes", "Shopping", "Nike Store", "2025-04-12"},
                {TransactionType.DEBIT, "180.00", "Doctor visit", "Healthcare", "City Hospital", "2025-04-15"},
                {TransactionType.CREDIT, "5000.00", "Salary deposit", "Salary", "Acme Corp", "2025-04-16"},
                {TransactionType.DEBIT, "55.00", "Book purchase", "Education", "Barnes & Noble", "2025-04-20"},
                {TransactionType.DEBIT, "1200.00", "Rent payment", "Housing", "Landlord LLC", "2025-03-01"},
                {TransactionType.CREDIT, "5000.00", "Salary deposit", "Salary", "Acme Corp", "2025-03-01"},
                {TransactionType.DEBIT, "250.00", "Car repair", "Transportation", "Auto Shop", "2025-03-10"},
            };

            for (Object[] row : data) {
                Transaction txn = new Transaction();
                txn.setType((TransactionType) row[0]);
                txn.setAmount(new BigDecimal((String) row[1]));
                txn.setDescription((String) row[2]);
                txn.setCategory((String) row[3]);
                txn.setCounterparty((String) row[4]);
                txn.setAccountId("ACC-001");
                txn.setTransactionDate(LocalDate.parse((String) row[5]));
                repo.save(txn);
            }
        };
    }
}
