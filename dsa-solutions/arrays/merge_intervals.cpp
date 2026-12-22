/**
 * Problem: Merge Intervals
 * Approach: Sort intervals by start time, then merge overlapping ranges greedily.
 * Time Complexity:  O(n log n) — dominated by sorting n intervals.
 * Space Complexity: O(n) — output vector stores merged intervals (O(log n) sort stack).  
 */
#include <algorithm>
#include <iostream>
#include <vector>

using namespace std;  

vector<vector<int>> mergeIntervals(vector<vector<int>> intervals) {
    if (intervals.empty()) return {};

    sort(intervals.begin(), intervals.end(), [](const vector<int>& a, const vector<int>& b) {
        return a[0] < b[0];
    });

    vector<vector<int>> merged = {intervals[0]};
    for (size_t i = 1; i < intervals.size(); ++i) {
        if (intervals[i][0] <= merged.back()[1]) {
            merged.back()[1] = max(merged.back()[1], intervals[i][1]);
        } else {
            merged.push_back(intervals[i]);
        }
    }
    return merged;
}

int main() {
    vector<vector<int>> input = {{1, 3}, {2, 6}, {8, 10}, {15, 18}};
    for (const auto& interval : mergeIntervals(input)) {
        cout << "[" << interval[0] << "," << interval[1] << "] ";
    }
    cout << "\n";
    return 0;
}
