/**
 * Problem: Two Sum
 * Approach: Single-pass hash map (std::unordered_map) storing value -> index.
 * Time Complexity:  O(n) average — single traversal with O(1) average hash lookup.
 * Space Complexity: O(n) — hash map stores up to n elements.
 */
#include <iostream>
#include <unordered_map>
#include <vector>

using namespace std;

vector<int> twoSum(const vector<int>& nums, int target) {
    unordered_map<int, int> seen;
    seen.reserve(nums.size());

    for (int i = 0; i < static_cast<int>(nums.size()); ++i) {
        int complement = target - nums[i];
        auto it = seen.find(complement);
        if (it != seen.end()) {
            return {it->second, i};
        }
        seen[nums[i]] = i;
    }
    return {};
}

int main() {
    vector<int> nums = {2, 7, 11, 15};
    vector<int> ans = twoSum(nums, 9);
    if (ans.size() == 2) {
        cout << ans[0] << " " << ans[1] << "\n";
    }
    return 0;
}
