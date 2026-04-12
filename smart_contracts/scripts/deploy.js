const hre = require("hardhat");

async function main() {
    console.log("Deploying LoanApprovalLog contract...");
    const [deployer] = await hre.ethers.getSigners();
    console.log("Deployer:", deployer.address);
    const deployerBalance = await hre.ethers.provider.getBalance(deployer.address);
    console.log("Deployer balance (ETH):", hre.ethers.formatEther(deployerBalance));
    
    const LoanApprovalLog = await hre.ethers.getContractFactory("LoanApprovalLog");
    const loanApprovalLog = await LoanApprovalLog.deploy();
    
    await loanApprovalLog.waitForDeployment();
    const deployedAddress = await loanApprovalLog.getAddress();
    
    console.log("LoanApprovalLog deployed to:", deployedAddress);
    
    // Save contract address and ABI to a file
    const fs = require('fs');
    const path = require('path');
    
    const contractInfo = {
        address: deployedAddress,
        abi: LoanApprovalLog.interface.formatJson(),
        network: hre.network.name,
        deploymentTime: new Date().toISOString()
    };
    
    const outputPath = path.join(__dirname, '../deployment-info.json');
    fs.writeFileSync(outputPath, JSON.stringify(contractInfo, null, 2));
    
    console.log("Deployment info saved to:", outputPath);
}

main()
    .then(() => process.exit(0))
    .catch((error) => {
        console.error(error);
        process.exit(1);
    });
