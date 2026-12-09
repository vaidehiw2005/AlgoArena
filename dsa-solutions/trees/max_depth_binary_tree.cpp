/**
 * Problem: Maximum Depth of Binary Tree
 * Approach: Post-order depth-first recursion: 1 + max(leftDepth, rightDepth).
 * Time Complexity:  O(n) — visits every node once.
 * Space Complexity: O(h) — recursion call stack up to tree height h (O(n) worst case, O(log n) balanced).
 */
#include <algorithm>
#include <iostream>

using namespace std;

struct TreeNode {
    int val;
    TreeNode* left;
    TreeNode* right;
    explicit TreeNode(int x) : val(x), left(nullptr), right(nullptr) {}
};

int maxDepth(TreeNode* root) {
    if (!root) return 0;
    return 1 + max(maxDepth(root->left), maxDepth(root->right));
}

int main() {
    TreeNode* root = new TreeNode(3);
    root->left = new TreeNode(9);
    root->right = new TreeNode(20);
    root->right->left = new TreeNode(15);
    root->right->right = new TreeNode(7);

    cout << maxDepth(root) << "\n";

    delete root->right->right;
    delete root->right->left;
    delete root->right;
    delete root->left;
    delete root;
    return 0;
}