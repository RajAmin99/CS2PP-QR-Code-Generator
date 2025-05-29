**Individual Refelction 32000291**


My main contribution to the project was building the ErrorCorrectionEngine class, which handles generating ECC codewords and applying QR code mask patterns. It picks the correct version (1 or 2) based on input size, uses reedsolo for Reed-Solomon encoding, and includes all 8 standard masks along with a penalty system to choose the best one.

Before writing any code, I used DeepSeek AI to help plan out the steps involved—from version detection to ECC generation and masking logic. That roadmap made it easier to stay focused while working through each part.

The biggest challenge I faced was linking my mask evaluation method to the Matrix Builder class, since that required coordination between how masking is applied and how the final matrix is assembled. It took a few rounds of testing and adjusting how data was passed between modules to get everything working correctly.

I kept the class modular so it could be used without depending too much on other parts of the codebase. I also made sure the outputs were easy to work with for anyone integrating it later. Overall, I’m happy with how it turned out and how it fit into the final project.