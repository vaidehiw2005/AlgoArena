/**
 * Problem: Coin Change (Minimum Coins)
 * Approach: 1D bottom-up DP where dp[a] = minimum coins needed to form amount a.
 * Time Complexity:  O(amount * coins.size())
 * Space Complexity: O(amount)
 */               
#include <algorithm>
#include <iostream>
#include <vector>

using namespace std;

int coinChange(const vector<int>& coins, int amount) {
    const int INF = amount + 1;
    vector<int> dp(amount + 1, INF);
    dp[0] = 0;

    for (int a = 1; a <= amount; ++a) {
        for (int coin : coins) {
            if (coin <= a && dp[a - coin] != INF) {
                dp[a] = min(dp[a], 1 + dp[a - coin]);
            }
        }
    }
    return (dp[amount] == INF) ? -1 : dp[amount];
}

int main() {
    vector<int> coins = {1, 2, 5};
    cout << coinChange(coins, 11) << "\n";
    return 0;
}
