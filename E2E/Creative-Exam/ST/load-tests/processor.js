let counter = 0; //  Keep a counter to ensure uniqueness across requests

module.exports = {
    generateUniqueUsername: (context, events, done) => {
        counter++;
        const uniqueUsername = `user${Date.now()}-${counter}`; // Very likely to be unique
        context.vars['username'] = uniqueUsername; // Store in Artillery's context
        return done(); //  Important:  Tell Artillery to move to the next step
    },
};