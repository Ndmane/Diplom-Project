module.exports = {
    apps: [
        {
            name: "development-server",
            script: "server.js",
            instances: 1,
            exec_mode: "fork",
            env: {
                NODE_ENV: "development",
                PORT: 3000,
                DB_NAME: "pagila",
            },
            watch: true,
            ignore_watch: ["node_modules", "tests", "coverage"],
        },
        {
            name: "testing-server",
            script: "server.js",
            instances: 1,
            exec_mode: "fork",
            env: {
                NODE_ENV: "testing",
                PORT: 3001,
                DB_NAME: "TEST",
            },
            watch: true,
            ignore_watch: ["node_modules", "tests", "coverage"],
        },
    ],
};