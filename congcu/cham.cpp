#include <iostream>
#include <sstream>
#include <string>

int main() {
    std::string line;
    int total = 0, correct = 0, handoffs = 0, wrongAnswers = 0;
    while (std::getline(std::cin, line)) {
        std::istringstream row(line);
        int expected, predicted;
        std::string extra;
        if (!(row >> expected >> predicted) || row >> extra || expected < 0 || predicted < 0) {
            return 1;
        }
        ++total;
        correct += expected == predicted;
        handoffs += expected == 0;
        wrongAnswers += expected == 0 && predicted != 0;
    }
    if (!total) return 1;
    std::cout << correct << ' ' << total << ' ' << wrongAnswers << ' ' << handoffs << '\n';
}

