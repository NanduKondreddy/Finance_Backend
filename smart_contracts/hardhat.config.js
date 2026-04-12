require("@nomicfoundation/hardhat-toolbox");
require("dotenv").config();

module.exports = {
    solidity: "0.8.19",
    networks: {
        ganache: {
            url: process.env.GANACHE_URL || "http://127.0.0.1:7545",
            // Use Ganache's default accounts (unlocked)
            accounts: {
                mnemonic: "test test test test test test test test test test test junk"
            }
        },
        sepolia: {
            url: process.env.INFURA_URL || "",
            accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : []
        }
    },
    etherscan: {
        apiKey: process.env.ETHERSCAN_API_KEY || ""
    }
};
