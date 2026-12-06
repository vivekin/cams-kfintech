const { useState, useRef, useEffect, createElement: h } = React;

// ---- identical to original Ie() ----
function Ie(d = 5) {
    const c = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789";
    return Array.from({
        length: d
    }, () => c.charAt(Math.floor(Math.random() * c.length))).join("")
}

// ---- identical to original Rt component (canvas + refresh button) ----
const Rt = ({
    onChange: d
}) => {
    const c = useRef(null),
        [h2, g] = useState(Ie()),
        j = l => {
            const P = c.current,
                n = P.getContext("2d"),
                b = 180,
                w = 50;
            P.width = b, P.height = w, n.fillStyle = "#f0f0f0", n.fillRect(0, 0, b, w);
            for (let f = 0; f < 100; f++) n.fillStyle = `rgba(0,0,0,${Math.random()*.3})`, n.beginPath(), n.arc(Math.random() * b, Math.random() * w, 1, 0, 2 * Math.PI), n.fill();
            for (let f = 0; f < l.length; f++) {
                const u = l[f];
                n.font = `${Math.floor(Math.random()*10+24)}px Arial`, n.fillStyle = `rgb(${Math.random()*100},${Math.random()*100},${Math.random()*100})`, n.save(), n.translate(30 * f + 15, 40), n.rotate((Math.random() - .5) * .5), n.fillText(u, 0, 0), n.restore()
            }
            for (let f = 0; f < 5; f++) n.strokeStyle = `rgba(0,0,0,${Math.random()})`, n.beginPath(), n.moveTo(Math.random() * b, Math.random() * w), n.lineTo(Math.random() * b, Math.random() * w), n.stroke()
        };
    useEffect(() => {
        j(h2), d && d(h2)
    }, [h2]);
    return h("div", null,
        h("div", { style: { display: "flex" } },
            h("canvas", {
                ref: c,
                style: { borderRadius: "4px", border: "1px solid #ccc" }
            }),
            h("button", {
                onClick: () => g(Ie()),
                style: { margin: "10px" },
                title: "Refresh testimg"
            }, "\u21bb")
        )
    );
};

// ---- parent: captcha value lives ONLY in state G ----
const App = () => {
    const [G, N] = useState(""),
        [F, Y] = useState(new Date().getTime());

    // verification, same comparison as original: G === <entered value>
    // then regenerate the captcha by changing the key F
    window.verifyCaptcha = value => {
        const ok = G === value;
        Y(new Date().getTime());
        return ok;
    };

    return h(Rt, { onChange: N, key: F });
};

ReactDOM.createRoot(document.getElementById("root")).render(h(App));
