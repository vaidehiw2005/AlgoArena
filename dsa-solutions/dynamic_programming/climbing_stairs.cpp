/**
 * Problem: Climbing Stairs
 * Approach: Space-optimized Fibonacci DP: ways(n) = ways(n - 1) + ways(n - 2).
 * Time Complexity:  O(n)
 * Space Complexity: O(1)    
 */
#include <iostream>

using namespace std;

int climbStairs(int n) {
    if (n <= 2) return n;
    int prev2 = 1;  // ways to reach step 1
    int prev1 = 2;  // ways to reach step 2

    for (int i = 3; i <= n; ++i) {
        int curr = prev1 + prev2;
        prev2 = prev1;
        prev1 = curr;
    }
    return prev1;
}

int main() {
    cout << climbStairs(5) << "\n";
    return 0;
}
